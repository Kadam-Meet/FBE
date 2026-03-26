from pydantic import BaseModel, ConfigDict, field_validator
from uuid import UUID


class BudgetCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    category: str
    amount: float
    month: int
    year: int

    @field_validator("month", mode="before")
    @classmethod
    def normalize_month(cls, value):
        if isinstance(value, int):
            if 1 <= value <= 12:
                return value
            raise ValueError("month must be between 1 and 12")

        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                raise ValueError("month is required")

            if raw.isdigit():
                parsed = int(raw)
                if 1 <= parsed <= 12:
                    return parsed

            month_lookup = {
                "january": 1,
                "february": 2,
                "march": 3,
                "april": 4,
                "may": 5,
                "june": 6,
                "july": 7,
                "august": 8,
                "september": 9,
                "october": 10,
                "november": 11,
                "december": 12,
            }
            mapped = month_lookup.get(raw.lower())
            if mapped:
                return mapped

        raise ValueError("Invalid month value")


class BudgetResponse(BaseModel):
    id: UUID
    category: str
    amount: float
    month: int
    year: int

    class Config:
        from_attributes = True