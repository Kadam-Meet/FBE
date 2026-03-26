from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from database import Base
from datetime import datetime
import uuid


class GroupExpense(Base):
    __tablename__ = "group_expenses"

    id = Column(Integer, primary_key=True, index=True)

    group_id = Column(Integer, ForeignKey("groups.id"))
    paid_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))

    description = Column(String)
    amount = Column(Float)

    created_at = Column(DateTime, default=datetime.utcnow)