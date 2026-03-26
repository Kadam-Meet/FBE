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

    class Config:
        from_attributes = True