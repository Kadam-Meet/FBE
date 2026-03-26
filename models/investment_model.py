from sqlalchemy import Column, String, Float, Integer, DateTime
from database import Base
import uuid
from datetime import datetime


class Investment(Base):
    __tablename__ = "investments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String)

    stock_name = Column(String)
    buy_price = Column(Float)
    sell_price = Column(Float)
    quantity = Column(Integer)

    tax_slab = Column(Float)

    created_at = Column(DateTime, default=datetime.utcnow)