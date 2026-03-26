from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class SettingsUpdate(BaseModel):
    avatar_url: Optional[str] = None
    default_currency: Optional[str] = None
    date_format: Optional[str] = None
    theme: Optional[str] = None

    email_notifications: Optional[bool] = None
    push_notifications: Optional[bool] = None
    bill_reminders: Optional[bool] = None
    weekly_report: Optional[bool] = None
    budget_alerts: Optional[bool] = None


class SettingsResponse(BaseModel):
    id: UUID
    user_id: UUID

    avatar_url: Optional[str]

    default_currency: str
    date_format: str
    theme: str

    email_notifications: bool
    push_notifications: bool
    bill_reminders: bool
    weekly_report: bool
    budget_alerts: bool

    class Config:
        from_attributes = True
