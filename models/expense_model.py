import uuid
import datetime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Date, Numeric, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class Expense(Base):
    __tablename__ = "expenses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))

    amount: Mapped[float] = mapped_column(Numeric)

    category: Mapped[str] = mapped_column(String)

    description: Mapped[str] = mapped_column(String)

    date: Mapped[datetime.date] = mapped_column(Date)

    payment_method: Mapped[str] = mapped_column(String)

    claim_status: Mapped[str] = mapped_column(String, default="pending")

    is_reimbursable: Mapped[bool] = mapped_column(Boolean, default=True)

    is_recurring: Mapped[bool] = mapped_column(Boolean, default=False)

    ai_categorized: Mapped[bool] = mapped_column(Boolean, default=False)

    ai_confidence: Mapped[float] = mapped_column(Numeric, nullable=True)