from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint,DateTime,Integer,Numeric,PrimaryKeyConstraint,Text
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column

class Base(DeclarativeBase):
    pass

class Candle(Base):
    __tablename__= "candles"
    __table_args__ = (
        PrimaryKeyConstraint("symbol","timeframe","open_time"),
        CheckConstraint("timeframe IN ('1m','5m','15m','1h','4h','1d')",
                        name="ck_candles_timeframe"),
        CheckConstraint("high >=low AND high >= open AND high>=close AND low<=open AND low<=close",
                        name="ck_candles_ohlc")
    )

    symbol : Mapped[str] = mapped_column(Text)
    timeframe : Mapped[str] = mapped_column(Text)
    open_time : Mapped[DateTime] = mapped_column(DateTime(timezone=True))
    open : Mapped[Decimal] = mapped_column(Numeric(20,8))
    high : Mapped[Decimal] = mapped_column(Numeric(20,8))
    low : Mapped[Decimal] = mapped_column(Numeric(20,8))
    close : Mapped[Decimal] = mapped_column(Numeric(20,8))
    volume : Mapped[Decimal] = mapped_column(Numeric(20,8))
    close_time : Mapped[DateTime] = mapped_column(DateTime(timezone=True))
    trade_count : Mapped[int] = mapped_column(Integer,default=0,server_default="0")