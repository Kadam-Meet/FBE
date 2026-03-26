from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.reminder_model import Reminder
from schemas.reminder_schema import ReminderCreate, ReminderUpdate, ReminderResponse
from datetime import datetime
import uuid

from auth.dependencies import get_current_user
from models.user_model import User

router = APIRouter(prefix="/reminders", tags=["Reminders"])


# GET ALL REMINDERS FOR CURRENT USER
@router.get("/", response_model=list[ReminderResponse])
def get_reminders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reminders = (
        db.query(Reminder)
        .filter(Reminder.user_id == current_user.id)
        .order_by(Reminder.due_date)
        .all()
    )
    return reminders


# CREATE REMINDER FOR CURRENT USER
@router.post("/", response_model=ReminderResponse)
def create_reminder(
    data: ReminderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reminder = Reminder(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        name=data.name,
        amount=data.amount,
        due_date=data.dueDate,
        is_paid=False,
        created_at=datetime.utcnow(),
    )

    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    return reminder


# MARK AS PAID
# @router.put("/{reminder_id}/paid")
# def mark_paid(reminder_id: str, db: Session = Depends(get_db)):

#     reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()

#     reminder.is_paid = True
#     db.commit()

#     return {"message": "Reminder marked as paid"}

@router.put("/{reminder_id}/paid")
def mark_paid(
    reminder_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reminder: Reminder = (
        db.query(Reminder)
        .filter(Reminder.id == reminder_id, Reminder.user_id == current_user.id)
        .first()
    )

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.is_paid = True

    db.commit()

    return {"message": "Reminder marked as paid"}


@router.put("/{reminder_id}", response_model=ReminderResponse)
def update_reminder(
    reminder_id: str,
    data: ReminderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reminder: Reminder = (
        db.query(Reminder)
        .filter(Reminder.id == reminder_id, Reminder.user_id == current_user.id)
        .first()
    )

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.name = data.name
    reminder.amount = data.amount
    reminder.due_date = data.dueDate

    db.commit()
    db.refresh(reminder)
    return reminder


# DELETE REMINDER
# DELETE REMINDER
@router.delete("/{reminder_id}")
def delete_reminder(
    reminder_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reminder = (
        db.query(Reminder)
        .filter(Reminder.id == reminder_id, Reminder.user_id == current_user.id)
        .first()
    )

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    db.delete(reminder)
    db.commit()

    return {"message": "Reminder deleted"}