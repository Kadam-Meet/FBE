# import uuid
# from sqlalchemy import Column, String, Date, Numeric, ForeignKey
# from sqlalchemy.dialects.postgresql import UUID
# from sqlalchemy.sql import func
# from database import Base

# class Income(Base):
#     __tablename__ = "income"

#     id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
#     user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
#     amount = Column(Numeric, nullable=False)
#     source = Column(String, nullable=False)
#     description = Column(String, nullable=False)
#     date = Column(Date, nullable=False)

import uuid
import datetime

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Date, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from database import Base


class Income(Base):
    __tablename__ = "income"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    amount: Mapped[float] = mapped_column(Numeric, nullable=False)

    source: Mapped[str] = mapped_column(String, nullable=False)

    description: Mapped[str] = mapped_column(String, nullable=False)

    date: Mapped[datetime.date] = mapped_column(Date, nullable=False)