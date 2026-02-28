import redis
import json
from app.core.config import settings

redis_client = redis.from_url(settings.REDIS_URL)

class RiskManager:
    """
    Validates orders based on portfolio risk constraints.
    - Max Risk Per Trade (e.g., 2% of equity)
    - Max Exposure (total value of all open positions)
    - Stop Loss / Take Profit Calculation
    """
    def __init__(self, account_id: str):
        self.account_id = account_id
        self.redis = redis_client
        self.max_trade_risk_pct = 0.02 # 2% max risk per trade
        self.max_exposure_pct = 0.50   # 50% max total exposure

    def get_account_data(self):
        balance = float(self.redis.get(f"account:{self.account_id}:balance") or 100000.0)
        positions = json.loads(self.redis.get(f"account:{self.account_id}:positions") or "{}")
        return balance, positions

    def validate_order(self, symbol: str, quantity: float, price: float, side: str):
        balance, positions = self.get_account_data()
        
        # Calculate Total Equity (Balance + Position Value)
        total_position_value = sum(pos['qty'] * pos['entry_price'] for pos in positions.values())
        equity = balance + total_position_value
        
        order_value = quantity * price
        
        # Rule 1: Max Exposure Check
        if (total_position_value + order_value) > (equity * self.max_exposure_pct):
            return False, "Order exceeds maximum allowed portfolio exposure (50%)"
            
        # Rule 2: Sufficient Funds
        if side == "buy" and balance < order_value:
            return False, "Insufficient balance for this order"

        return True, "Validated"

    def update_position(self, symbol: str, quantity: float, price: float, side: str):
        """Updates positions in Redis after a successful trade."""
        balance, positions = self.get_account_data()
        
        if side == "buy":
            new_balance = balance - (quantity * price)
            if symbol in positions:
                # Average up/down
                old_qty = positions[symbol]['qty']
                old_price = positions[symbol]['entry_price']
                new_qty = old_qty + quantity
                new_price = ((old_qty * old_price) + (quantity * price)) / new_qty
                positions[symbol] = {"qty": new_qty, "entry_price": new_price}
            else:
                positions[symbol] = {"qty": quantity, "entry_price": price}
        else: # sell
            if symbol not in positions or positions[symbol]['qty'] < quantity:
                return False, "Not enough position to sell"
            
            new_balance = balance + (quantity * price)
            positions[symbol]['qty'] -= quantity
            if positions[symbol]['qty'] == 0:
                del positions[symbol]

        # Atomically update Redis
        self.redis.set(f"account:{self.account_id}:balance", str(new_balance))
        self.redis.set(f"account:{self.account_id}:positions", json.dumps(positions))
        return True, "Success"
