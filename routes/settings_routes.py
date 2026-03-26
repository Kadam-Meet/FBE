from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from auth.dependencies import get_current_user
from models.user_model import User
from models.settings_model import Settings
from schemas.settings_schema import SettingsUpdate, SettingsResponse

router = APIRouter(prefix="/settings", tags=["Settings"])


def _get_or_create_settings(db: Session, user_id):
    row = db.query(Settings).filter(Settings.user_id == user_id).first()
    if row:
        return row

    row = Settings(user_id=user_id)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/", response_model=SettingsResponse)
def get_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _get_or_create_settings(db, current_user.id)


@router.put("/", response_model=SettingsResponse)
def update_settings(
    payload: SettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = _get_or_create_settings(db, current_user.id)

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(row, key, value)

    db.commit()
    db.refresh(row)
    return row
