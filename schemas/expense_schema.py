from pydantic import BaseModel, ConfigDict, Field, field_validator
import datetime
from uuid import UUID


class ExpenseCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    amount: float
    category: str
    description: str
    date: datetime.date
    payment_method: str = Field(alias="paymentMethod")
    claim_status: str = Field(default="pending", alias="claimStatus")
    is_reimbursable: bool = Field(default=True, alias="isReimbursable")

    @field_validator("date", mode="before")
    @classmethod
    def normalize_date(cls, value):
        if isinstance(value, datetime.date):
            return value
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                raise ValueError("date is required")

            # Accept ISO-like values, including datetime strings.
            try:
                return datetime.date.fromisoformat(raw[:10])
            except ValueError:
                pass

            # Accept dd-mm-yyyy and dd/mm/yyyy from OCR/UI inputs.
            for fmt in ("%d-%m-%Y", "%d/%m/%Y"):
                try:
                    return datetime.datetime.strptime(raw, fmt).date()
                except ValueError:
                    continue

        raise ValueError("Invalid date format")


class ExpenseResponse(BaseModel):
    id: UUID
    amount: float
    category: str
    description: str
    date: datetime.date
    payment_method: str
    claim_status: str
    is_reimbursable: bool

    class Config:
        from_attributes = True


class ExpenseUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    amount: float | None = None
    category: str | None = None
    description: str | None = None
    date: datetime.date | None = None
    payment_method: str | None = Field(default=None, alias="paymentMethod")
    claim_status: str | None = Field(default=None, alias="claimStatus")
    is_reimbursable: bool | None = Field(default=None, alias="isReimbursable")

    @field_validator("date", mode="before")
    @classmethod
    def normalize_optional_date(cls, value):
        if value is None:
            return None
        if isinstance(value, datetime.date):
            return value
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return None

            try:
                return datetime.date.fromisoformat(raw[:10])
            except ValueError:
                pass

            for fmt in ("%d-%m-%Y", "%d/%m/%Y"):
                try:
                    return datetime.datetime.strptime(raw, fmt).date()
                except ValueError:
                    continue

        raise ValueError("Invalid date format")

