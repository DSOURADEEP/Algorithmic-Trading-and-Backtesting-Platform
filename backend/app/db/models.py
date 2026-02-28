from sqlalchemy import Column, String, Float, DateTime
from app.db.database import Base

class MarketData(Base):
    __tablename__ = "market_data"
    time = Column(DateTime, primary_key=True, index=True)
    symbol = Column(String, primary_key=True, index=True)
    price = Column(Float)
    volume = Column(Float)
