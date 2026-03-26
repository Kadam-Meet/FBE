import os
import smtplib
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user_model import User
from schemas.user import (
    UserRegister,
    UserLogin,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    UpdateProfileRequest,
    ChangePasswordRequest,
)
from auth.password import hash_password, verify_password
from auth.jwt_handler import (
    create_access_token,
    create_password_reset_token,
    decode_password_reset_token,
)
from auth.dependencies import get_current_user
from models.income_model import Income
from models.expense_model import Expense
from models.budget_model import Budget
from models.reminder_model import Reminder
from models.group_model import Group
from models.group_member_model import GroupMember
from models.group_expense_model import GroupExpense
from models.group_expense_split_model import GroupExpenseSplit
from models.group_settlement_model import GroupSettlement
from models.settings_model import Settings

router = APIRouter(prefix="/auth", tags=["Auth"])


def send_password_reset_email(to_email: str, reset_token: str) -> None:
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    from_email = os.getenv("SMTP_FROM_EMAIL") or smtp_username
    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")

    if not smtp_host or not from_email:
        raise RuntimeError("SMTP email service is not configured")

    reset_link = f"{frontend_url}/reset-password?token={reset_token}"

    message = EmailMessage()
    message["Subject"] = "Reset your FinanceAI password"
    message["From"] = from_email
    message["To"] = to_email
    message.set_content(
        "\n".join([
            "We received a request to reset your password.",
            f"Open this link to continue: {reset_link}",
            "If you did not request this, you can ignore this email.",
        ])
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        server.starttls()
        if smtp_username and smtp_password:
            server.login(smtp_username, smtp_password)
        server.send_message(message)


@router.post("/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()

    return {"message": "User registered successfully"}


@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user or not verify_password(user.password, str(db_user.password)):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    token = create_access_token({"user_id": str(db_user.id)})

    return {"access_token": token, "token_type": "bearer"}


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    # JWT is stateless; frontend will clear the token.
    return {"message": "Logged out successfully"}


@router.get("/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email
    }


@router.put("/profile")
def update_profile(
    payload: UpdateProfileRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(User).filter(User.email == payload.email, User.id != current_user.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already in use")

    current_user.name = payload.name
    current_user.email = payload.email
    db.commit()
    db.refresh(current_user)

    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
    }


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(payload.current_password, str(current_user.password)):
        raise HTTPException(status_code=400, detail="Current password is incorrect")

    if len(payload.new_password) < 6:
        raise HTTPException(status_code=400, detail="New password must be at least 6 characters")

    current_user.password = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password updated successfully"}


@router.post("/logout-all")
def logout_all(current_user: User = Depends(get_current_user)):
    # JWT is stateless in this app. Frontend should clear local tokens.
    return {"message": "All sessions logged out"}


@router.delete("/account")
def delete_account(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = current_user.id

    group_ids = [row[0] for row in db.query(Group.id).filter(Group.created_by == user_id).all()]

    if group_ids:
        expense_ids = [row[0] for row in db.query(GroupExpense.id).filter(GroupExpense.group_id.in_(group_ids)).all()]
        if expense_ids:
            db.query(GroupExpenseSplit).filter(GroupExpenseSplit.expense_id.in_(expense_ids)).delete(synchronize_session=False)
        db.query(GroupSettlement).filter(GroupSettlement.group_id.in_(group_ids)).delete(synchronize_session=False)
        db.query(GroupExpense).filter(GroupExpense.group_id.in_(group_ids)).delete(synchronize_session=False)
        db.query(GroupMember).filter(GroupMember.group_id.in_(group_ids)).delete(synchronize_session=False)
        db.query(Group).filter(Group.id.in_(group_ids)).delete(synchronize_session=False)

    db.query(GroupExpenseSplit).filter(GroupExpenseSplit.user_id == user_id).delete(synchronize_session=False)
    db.query(GroupSettlement).filter(
        (GroupSettlement.from_user_id == user_id) | (GroupSettlement.to_user_id == user_id)
    ).delete(synchronize_session=False)
    db.query(GroupExpense).filter(GroupExpense.paid_by == user_id).delete(synchronize_session=False)
    db.query(GroupMember).filter(GroupMember.user_id == user_id).delete(synchronize_session=False)

    db.query(Reminder).filter(Reminder.user_id == user_id).delete(synchronize_session=False)
    db.query(Budget).filter(Budget.user_id == user_id).delete(synchronize_session=False)
    db.query(Expense).filter(Expense.user_id == user_id).delete(synchronize_session=False)
    db.query(Income).filter(Income.user_id == user_id).delete(synchronize_session=False)
    db.query(Settings).filter(Settings.user_id == user_id).delete(synchronize_session=False)

    db.query(User).filter(User.id == user_id).delete(synchronize_session=False)
    db.commit()

    return {"message": "Account deleted successfully"}


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email
    }


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()

    if user:
        reset_token = create_password_reset_token(payload.email)
        try:
            send_password_reset_email(payload.email, reset_token)
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Failed to send reset email: {str(exc)}") from exc

    # Keep generic response to avoid exposing account existence.
    return {"message": "If the email exists, a password reset link has been sent"}


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    email = decode_password_reset_token(payload.token)

    if not email:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    if len(payload.new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.password = hash_password(payload.new_password)
    db.commit()

    return {"message": "Password reset successful"}