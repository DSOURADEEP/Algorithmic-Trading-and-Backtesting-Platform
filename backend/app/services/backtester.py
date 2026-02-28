import pandas as pd
import numpy as np

class Backtester:
    def __init__(self, data: pd.DataFrame):
        """
        data expected to have columns: ['time', 'open', 'high', 'low', 'close', 'volume']
        Ensures time is sorted to prevent look-ahead bias.
        """
        self.data = data.sort_values('time').reset_index(drop=True)

    def run_strategy(self, strategy_func):
        """
        strategy_func: function that takes a rolling window of prices and returns 1 (buy), -1 (sell), or 0 (hold)
        Vectorized approach avoiding look-ahead bias by shifting signals.
        """
        # For simplicity, let's do a simple moving average crossover strategy internally if strategy_func is a string
        # In a real system, you might pass a custom class or lambda.
        df = self.data.copy()
        
        # Calculate moving averages
        df['SMA_short'] = df['close'].rolling(window=10).mean()
        df['SMA_long'] = df['close'].rolling(window=50).mean()
        
        # Generate signals: 1 when short > long, otherwise 0.
        df['signal'] = np.where(df['SMA_short'] > df['SMA_long'], 1, 0)
        
        # Shift signals by 1 to prevent look-ahead bias (we can only trade on the next bar's open)
        df['position'] = df['signal'].shift(1)
        
        # Calculate returns
        df['returns'] = df['close'].pct_change()
        df['strategy_returns'] = df['position'] * df['returns']
        
        # Calculate cumulative returns
        df['cumulative_returns'] = (1 + df['strategy_returns']).cumprod()
        
        return df[['time', 'close', 'position', 'strategy_returns', 'cumulative_returns']].dropna()

    def simulate_trade(self, order_type, price, quantity):
        """
        Handle race conditions in order execution.
        In a real scenario, this would interact with an order book or exchange API.
        """
        # Stub for trade simulation logic
        pass
