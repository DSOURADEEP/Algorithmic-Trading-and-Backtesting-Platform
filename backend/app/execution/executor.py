import redis
import time
from app.core.config import settings

redis_client = redis.from_url(settings.REDIS_URL)

class OrderExecutor:
    """
    Simulates order execution and manages race conditions using Redis locks.
    """
    def __init__(self):
        self.client = redis_client

    def execute_trade(self, account_id: str, symbol: str, quantity: float, price: float):
        """
        Executes a trade. Uses distributed lock to prevent race conditions 
        when updating account balances or positions.
        """
        lock_key = f"lock:account:{account_id}"
        
        # Acquire lock
        with self.client.lock(lock_key, timeout=5, blocking_timeout=2):
            try:
                # Simulate balance fetch and update
                balance_key = f"account:{account_id}:balance"
                current_balance_raw = self.client.get(balance_key)
                
                if current_balance_raw is None:
                    current_balance = 100000.0 # Default starting balance
                else:
                    current_balance = float(current_balance_raw)
                
                cost = quantity * price
                
                if current_balance >= cost:
                    # Execute
                    new_balance = current_balance - cost
                    self.client.set(balance_key, str(new_balance))
                    print(f"Trade executed: {quantity} {symbol} @ {price}. New balance: {new_balance}")
                    return True, new_balance
                else:
                    print(f"Insufficient funds: {current_balance} < {cost}")
                    return False, current_balance
            except Exception as e:
                print(f"Execution error: {e}")
                return False, 0.0
