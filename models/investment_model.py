from sqlalchemy import Column, String, Float, Integer, DateTime
from database import Base
import uuid
from datetime import datetime


class Investment(Base):
    __tablename__ = "investments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String)

    stock_name = Column(String)
    investment_type = Column(String, default="stocks")
    buy_price = Column(Float)
    sell_price = Column(Float, nullable=True)
    quantity = Column(Integer)
    buy_date = Column(DateTime, default=datetime.utcnow)
    sell_date = Column(DateTime, nullable=True)

    tax_slab = Column(Float)
    status = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)