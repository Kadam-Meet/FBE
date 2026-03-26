from sqlalchemy import Column, String, Float, Boolean, DateTime, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from database import Base
from datetime import datetime, date
import uuid


class Reminder(Base):
    __tablename__ = "bill_reminders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Owner of this reminder
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)

    due_date = Column(Date, nullable=False)

    is_paid = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)