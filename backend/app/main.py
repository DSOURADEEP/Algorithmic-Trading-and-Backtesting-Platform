import asyncio
import json
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from sqlalchemy.orm import Session
from app.db.database import get_db, engine, Base
from app.db.models import MarketData
from app.services.kafka_client import KafkaService
from app.worker.tasks import run_backtest_task
from app.services.orderbook_service import OrderBookSimulator
from app.execution.risk_manager import RiskManager

Base.metadata.create_all(bind=engine)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Failed to send message: {e}")

# Global instances
manager = ConnectionManager()
kafka_service = None
orderbook_sim = OrderBookSimulator()
risk_manager = RiskManager("default_user")

@asynccontextmanager
async def lifespan(app: FastAPI):
    global kafka_service
    # Initialize Kafka service (may fail if Kafka is not running, handle gracefully)
    try:
        kafka_service = KafkaService()
        asyncio.create_task(consume_kafka_messages())
        asyncio.create_task(broadcast_orderbook())
        asyncio.create_task(simulate_continuous_market_data())
        logger.info("Background tasks started.")
    except Exception as e:
        logger.error(f"Failed to start background tasks: {e}")
    yield
    # Cleanup
    if kafka_service:
        kafka_service.consumer.close()

app = FastAPI(title="Real Time Trading API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def consume_kafka_messages():
    """Background task to consume from Kafka and broadcast to WebSockets"""
    global kafka_service
    loop = asyncio.get_event_loop()
    while True:
        try:
            msg = await loop.run_in_executor(None, kafka_service.consume)
            if msg:
                await manager.broadcast({"type": "market_data", "data": msg})
        except Exception as e:
            logger.error(f"Error consuming Kafka: {e}")
            await asyncio.sleep(1)
        await asyncio.sleep(0.01)

async def broadcast_orderbook():
    """Simulate orderbook updates for all symbols at 500ms intervals"""
    while True:
        for symbol in ["BTC/USD", "ETH/USD", "SOL/USD"]:
            snapshot = orderbook_sim.get_snapshot(symbol)
            if snapshot:
                await manager.broadcast({"type": "orderbook", "data": snapshot})
        await asyncio.sleep(0.5)

async def simulate_continuous_market_data():
    """Periodically pushes market data to Kafka for all symbols to maintain live charts"""
    global kafka_service
    while True:
        if kafka_service:
            for symbol in ["BTC/USD", "ETH/USD", "SOL/USD"]:
                snapshot = orderbook_sim.get_snapshot(symbol)
                if snapshot:
                    message = {
                        "time": asyncio.get_event_loop().time(), # Simplified time for simulation
                        "symbol": symbol,
                        "price": snapshot["mid_price"],
                        "volume": random.uniform(0.1, 5.0),
                        "actual_time": datetime.now().isoformat()
                    }
                    kafka_service.produce(message)
        await asyncio.sleep(1.0) # One tick per second per symbol

from datetime import datetime
import random


@app.websocket("/ws/trading")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/portfolio")
async def get_portfolio():
    balance, positions = risk_manager.get_account_data()
    return {"balance": balance, "positions": positions}

@app.post("/api/order")
async def place_order(order: dict):
    # order format: {"symbol": "BTC/USD", "qty": 0.1, "price": 50000, "side": "buy"}
    is_valid, message = risk_manager.validate_order(
        order['symbol'], order['qty'], order['price'], order['side']
    )
    
    if not is_valid:
        return {"status": "rejected", "reason": message}
    
    success, res_msg = risk_manager.update_position(
        order['symbol'], order['qty'], order['price'], order['side']
    )
    
    if success:
        return {"status": "executed", "message": res_msg}
    else:
        return {"status": "failed", "reason": res_msg}


@app.post("/api/backtest")
async def start_backtest(data: List[dict]):
    """
    Accepts JSON historical data and queues it for backtesting using Celery
    """
    # Queue task
    task = run_backtest_task.delay(json.dumps(data))
    return {"task_id": task.id, "status": "Queued"}

@app.get("/api/backtest/{task_id}")
async def get_backtest_result(task_id: str):
    """
    Get the result of a backtest
    """
    task = run_backtest_task.AsyncResult(task_id)
    if task.state == 'PENDING':
        return {"status": "Pending"}
    elif task.state != 'FAILURE':
        return {"status": "Completed", "result": json.loads(task.result)}
    else:
        return {"status": "Failed", "error": str(task.info)}

@app.post("/api/simulate_market_data")
async def simulate_market_data(message: dict):
    """
    Endpoint to manually push market data to Kafka (for testing without external feeds)
    """
    if kafka_service:
        kafka_service.produce(message)
        return {"status": "Produced to Kafka"}
    return {"status": "Kafka service not available"}
