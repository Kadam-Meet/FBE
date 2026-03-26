import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from database import Base


class Settings(Base):
    __tablename__ = "settings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True, index=True)

    avatar_url = Column(String, nullable=True)

    default_currency = Column(String, nullable=False, default="INR")
    date_format = Column(String, nullable=False, default="DD/MM/YYYY")
    theme = Column(String, nullable=False, default="system")

    email_notifications = Column(Boolean, nullable=False, default=True)
    push_notifications = Column(Boolean, nullable=False, default=True)
    bill_reminders = Column(Boolean, nullable=False, default=True)
    weekly_report = Column(Boolean, nullable=False, default=False)
    budget_alerts = Column(Boolean, nullable=False, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
