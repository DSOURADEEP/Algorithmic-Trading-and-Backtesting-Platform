# AlgoTradeX: Real-Time Algorithmic Trading & Backtesting Platform

AlgoTradeX is a high-performance, full-stack trading platform designed for sub-second execution, real-time market depth visualization, and rigorous strategy backtesting. Built with a modern distributed architecture, it ensures data integrity, prevents look-ahead bias, and manages concurrent order execution with atomic risk controls.

## 🚀 Core Features

- **Real-Time Data Pipeline:** High-throughput market data ingestion using **Apache Kafka**.
- **Sub-Second Streaming:** Live price and Order Book updates broadcasted via **FastAPI WebSockets**.
- **Vectorized Backtesting:** Asynchronous strategy simulation using **Pandas/NumPy** with built-in protection against look-ahead bias.
- **Atomic Risk Manager:** Redis-backed order validation preventing over-exposure and race conditions.
- **Visual Market Depth:** Professional-grade Limit Order Book (LOB) with volume heatmaps.
- **Modern UI:** Built with **Next.js**, **TailwindCSS**, and **TradingView Lightweight Charts**.

## 🛠 Tech Stack

- **Frontend:** Next.js 14, TypeScript, TailwindCSS, Lightweight Charts.
- **API:** FastAPI (Python), WebSockets.
- **Data Pipeline:** Apache Kafka, Zookeeper.
- **Task Orchestration:** Celery, Redis.
- **Database:** TimescaleDB (PostgreSQL extension for time-series).
- **State/Locking:** Redis.

## 🏗 Architecture

```text
[ Live Market Data ] --> [ Kafka Topic ] --> [ FastAPI Consumer ] --> [ WebSockets ] --> [ Next.js UI ]
                               |
                               +------> [ TimescaleDB ] (Historical Storage)
                               |
[ User Actions ] ------> [ Risk Manager ] --> [ Redis Lock ] --> [ Order Execution ]
                               |
[ Backtest Request ] --> [ Celery Worker ] --> [ Pandas Vectorization ] --> [ Result API ]
```

## 🚦 Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.12+
- Node.js 18+

### 1. Infrastructure (Docker)
Spin up Kafka, TimescaleDB, and Redis:
```bash
docker-compose up -d
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

### 3. Celery Worker
In a new terminal (with venv activated):
```bash
cd backend
celery -A app.worker.celery_app worker --loglevel=info --pool=solo
```

### 4. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 📊 Usage

1. **Live Stream:** Visit `http://localhost:3000` to see the live BTC/USD chart and Order Book.
2. **Simulation:** Use the "Inject Tick" button to manually push market data into the Kafka pipeline.
3. **Trading:** Execute BUY/SELL orders. The **Risk Manager** will validate your balance and portfolio exposure in real-time.
4. **Backtesting:** Run the Vector Backtester to simulate an SMA Crossover strategy on 100 historical intervals.

## ⚖️ License
MIT License - see [LICENSE](LICENSE) for details.
