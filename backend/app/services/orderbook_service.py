import random

class OrderBookSimulator:
    """
    Simulates high-performance LOBs for multiple symbols.
    """
    def __init__(self):
        self.symbols = {
            "BTC/USD": {"price": 50000.0, "spread": 0.5},
            "ETH/USD": {"price": 2500.0, "spread": 0.1},
            "SOL/USD": {"price": 100.0, "spread": 0.05}
        }
        self.depth_levels = 10

    def get_snapshot(self, symbol: str):
        """Generates a LOB snapshot for a specific symbol."""
        if symbol not in self.symbols:
            return None
            
        config = self.symbols[symbol]
        # Drift price
        config["price"] += random.uniform(-config["price"] * 0.0002, config["price"] * 0.0002)
        
        mid_price = config["price"]
        spread = config["spread"]
        
        bids = []
        asks = []
        
        for i in range(self.depth_levels):
            bid_price = mid_price - (spread / 2) - (i * (mid_price * 0.0001))
            ask_price = mid_price + (spread / 2) + (i * (mid_price * 0.0001))
            
            bids.append({"price": round(bid_price, 2), "quantity": round(random.uniform(0.1, 10.0), 4)})
            asks.append({"price": round(ask_price, 2), "quantity": round(random.uniform(0.1, 10.0), 4)})

        return {
            "symbol": symbol,
            "mid_price": round(mid_price, 2),
            "bids": sorted(bids, key=lambda x: x['price'], reverse=True),
            "asks": sorted(asks, key=lambda x: x['price'])
        }

