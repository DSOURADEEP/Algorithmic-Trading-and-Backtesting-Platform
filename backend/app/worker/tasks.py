from app.worker.celery_app import celery_app
import pandas as pd
from app.services.backtester import Backtester
import json

@celery_app.task
def run_backtest_task(data_json: str):
    """
    Run backtest asynchronously
    """
    data_list = json.loads(data_json)
    df = pd.DataFrame(data_list)
    # Ensure correct data types
    df['time'] = pd.to_datetime(df['time'])
    df['close'] = df['close'].astype(float)
    
    backtester = Backtester(df)
    results = backtester.run_strategy("sma_crossover")
    
    # Return as JSON string
    return results.to_json(orient='records')
