
from enum import Enum

from sqlalchemy import (BigInteger, Column, DateTime, Enum, Float, ForeignKey,
                        Integer, String, func)
from sqlalchemy.orm import declarative_base, relationship


class IntervalEnum(Enum):
    day = "day"
    minute = "minute"
    hour = "hour"


Base = declarative_base()

class Asset(Base):
    __tablename__ = "assets"
    id = Column(Integer, primary_key=True)
    ticker = Column(String(16), unique=True, nullable=False)
    name = Column(String(128))
    exchange = Column(String(32))
    quote_type = Column(String(32))
    last_updated = Column(DateTime, server_default=func.now(), onupdate=func.now())


class HistoricalPrice(Base):
    __tablename__ = "historical_prices"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    asset_id = Column(Integer, ForeignKey("assets.id"))
    datetime = Column(DateTime, nullable=False)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(BigInteger)
    interval_type = Column(String[3])
    asset = relationship("Asset")


class RealtimeTick(Base):
    __tablename__ = "realtime_ticks"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    asset_id = Column(Integer, ForeignKey("assets.id"))
    datetime = Column(DateTime, nullable=False)
    price = Column(Float)
    change = Column(Float)
    change_percent = Column(Float)
    day_volume = Column(BigInteger)
    exchange = Column(String(32))
    last_size = Column(BigInteger)
    market_hours = Column(Integer)
    asset = relationship("Asset")
