from sqlalchemy import Column, Integer, String, Float, DateTime, UniqueConstraint, Boolean
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class SymbolConfig(Base):
    __tablename__ = 'symbol_config'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(50), nullable=False, unique=True)
    market_type = Column(String(20), nullable=False) # crypto, us_stock, a_stock, hk_stock, jp_stock, eu_stock
    is_active = Column(Boolean, default=False)
    intervals = Column(String(200), default="1d") # e.g. "1m,5m,15m,30m,1h,1d,1wk,1mo"

    def __repr__(self):
        return f"<SymbolConfig(symbol='{self.symbol}', active={self.is_active})>"

class MarketData(Base):
    __tablename__ = 'market_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(50), nullable=False, index=True)
    market_type = Column(String(20), nullable=False, index=True)
    interval = Column(String(10), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    
    open = Column(Float, nullable=True)
    high = Column(Float, nullable=True)
    low = Column(Float, nullable=True)
    close = Column(Float, nullable=True)
    volume = Column(Float, nullable=True)
    
    __table_args__ = (
        UniqueConstraint('symbol', 'interval', 'timestamp', name='uix_symbol_interval_time'),
    )

    def __repr__(self):
        return f"<MarketData(symbol='{self.symbol}', time='{self.timestamp}', close={self.close})>"
