from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, aliased
from typing import List
import uuid

from database import get_db
from models.group_model import Group
from models.group_member_model import GroupMember
from models.group_expense_model import GroupExpense
from models.group_expense_split_model import GroupExpenseSplit
from models.group_settlement_model import GroupSettlement
from models.user_model import User
from schemas.group_schema import (
    GroupCreate,
    GroupResponse,
    AddMember,
    GroupMemberResponse,
    GroupExpenseCreate,
    GroupExpenseResponse,
    GroupSettlementCreate,
    GroupSettlementResponse,
)
from auth.dependencies import get_current_user

router = APIRouter(prefix="/groups", tags=["Groups"])


@router.delete("/{group_id}")
def delete_group(
    group_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if group.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only group creator can delete group")

    # Hard delete dependent records first to satisfy FK constraints.
    db.query(GroupSettlement).filter(GroupSettlement.group_id == group_id).delete(synchronize_session=False)
    expense_ids = [row[0] for row in db.query(GroupExpense.id).filter(GroupExpense.group_id == group_id).all()]
    if expense_ids:
        db.query(GroupExpenseSplit).filter(GroupExpenseSplit.expense_id.in_(expense_ids)).delete(synchronize_session=False)
    db.query(GroupExpense).filter(GroupExpense.group_id == group_id).delete(synchronize_session=False)
    db.query(GroupMember).filter(GroupMember.group_id == group_id).delete(synchronize_session=False)
    db.query(Group).filter(Group.id == group_id).delete(synchronize_session=False)

    db.commit()

    return {"message": "Group deleted successfully"}

@router.post("/", response_model=GroupResponse)
def create_group(
    group: GroupCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    new_group = Group(
        name=group.name,
        description=group.description,
        created_by=current_user.id
    )

    db.add(new_group)
    db.commit()
    db.refresh(new_group)

    # add creator as member
    member = GroupMember(
        group_id=new_group.id,
        user_id=current_user.id
    )

    db.add(member)
    db.commit()

    return new_group


@router.post("/{group_id}/members")
def add_member_to_group(
    group_id: int,
    member: AddMember,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if group.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only group creator can add members")

    user = db.query(User).filter(User.email == member.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User with this email not found")

    existing_membership = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == user.id
    ).first()
    if existing_membership:
        raise HTTPException(status_code=400, detail="User is already a member of this group")

    db_member = GroupMember(
        group_id=group_id,
        user_id=user.id
    )
    db.add(db_member)
    db.commit()

    return {
        "message": "Member added successfully",
        "member": {
            "user_id": str(user.id),
            "name": user.name,
            "email": user.email,
        }
    }


@router.delete("/{group_id}/members/{user_id}")
def remove_member_from_group(
    group_id: int,
    user_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if group.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only group creator can remove members")

    if str(group.created_by) == user_id:
        raise HTTPException(status_code=400, detail="Group creator cannot be removed")

    membership = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == user_id
    ).first()
    if not membership:
        raise HTTPException(status_code=404, detail="Member not found in this group")

    db.delete(membership)
    db.commit()

    return {"message": "Member removed successfully"}

@router.get("/", response_model=List[GroupResponse])
def get_groups(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    groups = db.query(Group).outerjoin(
        GroupMember,
        GroupMember.group_id == Group.id
    ).filter(
        (Group.created_by == current_user.id) |
        (GroupMember.user_id == current_user.id)
    ).distinct().all()

    return groups


@router.get("/{group_id}/members", response_model=List[GroupMemberResponse])
def get_group_members(
    group_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    membership = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ).first()

    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if not membership and group.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not a member of this group")

    members = db.query(User).join(
        GroupMember,
        GroupMember.user_id == User.id
    ).filter(
        GroupMember.group_id == group_id
    ).all()

    return [
        {
            "user_id": str(member.id),
            "name": member.name,
            "email": member.email,
        }
        for member in members
    ]

@router.post("/expense", response_model=GroupExpenseResponse)
def add_group_expense(
    expense: GroupExpenseCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    membership = db.query(GroupMember).filter(
        GroupMember.group_id == expense.group_id,
        GroupMember.user_id == current_user.id
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="You are not a member of this group")

    group_members = db.query(GroupMember).filter(GroupMember.group_id == expense.group_id).all()
    member_ids = {str(member.user_id) for member in group_members}

    split_type = expense.split_type.lower().strip()
    if split_type not in {"equal", "custom"}:
        raise HTTPException(status_code=400, detail="split_type must be either 'equal' or 'custom'")

    split_rows = []
    if split_type == "custom":
        if not expense.splits:
            raise HTTPException(status_code=400, detail="Custom split requires splits")

        provided_user_ids = set()
        total_split = 0.0
        for split in expense.splits:
            if split.amount <= 0:
                raise HTTPException(status_code=400, detail="Split amount must be positive")
            if split.user_id not in member_ids:
                raise HTTPException(status_code=400, detail="Split user must be a group member")
            if split.user_id in provided_user_ids:
                raise HTTPException(status_code=400, detail="Duplicate user in split data")

            provided_user_ids.add(split.user_id)
            total_split += split.amount
            split_rows.append({"user_id": split.user_id, "amount": float(split.amount)})

        if abs(total_split - float(expense.amount)) > 0.01:
            raise HTTPException(status_code=400, detail="Sum of split amounts must equal total amount")
    else:
        if not group_members:
            raise HTTPException(status_code=400, detail="Group has no members")

        per_member_amount = float(expense.amount) / len(group_members)
        split_rows = [
            {"user_id": str(member.user_id), "amount": float(per_member_amount)}
            for member in group_members
        ]

    new_expense = GroupExpense(
        group_id=expense.group_id,
        description=expense.description,
        amount=expense.amount,
        paid_by=current_user.id,
    )

    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)

    for row in split_rows:
        db.add(
            GroupExpenseSplit(
                expense_id=new_expense.id,
                user_id=row["user_id"],
                amount=row["amount"],
            )
        )
    db.commit()

    return {
        "id": new_expense.id,
        "group_id": new_expense.group_id,
        "description": new_expense.description,
        "amount": float(new_expense.amount),
        "paid_by": str(new_expense.paid_by),
        "paid_by_name": current_user.name,
        "created_at": new_expense.created_at,
        "split_type": split_type,
        "splits": split_rows,
    }

@router.get("/{group_id}/expenses", response_model=List[GroupExpenseResponse])
def get_group_expenses(
    group_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    membership = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="You are not a member of this group")

    rows = db.query(GroupExpense, User).join(
        User,
        User.id == GroupExpense.paid_by
    ).filter(
        GroupExpense.group_id == group_id
    ).order_by(
        GroupExpense.created_at.desc()
    ).all()

    expense_ids = [expense.id for expense, _user in rows]
    split_records = db.query(GroupExpenseSplit).filter(
        GroupExpenseSplit.expense_id.in_(expense_ids)
    ).all() if expense_ids else []

    split_map = {}
    for split in split_records:
        split_map.setdefault(split.expense_id, []).append(
            {
                "user_id": str(split.user_id),
                "amount": float(split.amount),
            }
        )

    result = []
    for expense, user in rows:
        splits = split_map.get(expense.id, [])
        if not splits:
            inferred_split_type = "equal"
        else:
            amounts = [float(item["amount"]) for item in splits]
            first = amounts[0]
            inferred_split_type = "equal" if all(abs(val - first) <= 0.01 for val in amounts) else "custom"

        result.append(
            {
                "id": expense.id,
                "group_id": expense.group_id,
                "description": expense.description,
                "amount": float(expense.amount),
                "paid_by": str(expense.paid_by),
                "paid_by_name": user.name,
                "created_at": expense.created_at,
                "split_type": inferred_split_type,
                "splits": splits,
            }
        )

    return result


@router.get("/{group_id}/settlements", response_model=List[GroupSettlementResponse])
def get_group_settlements(
    group_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    membership = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="You are not a member of this group")

    from_user = aliased(User)
    to_user = aliased(User)

    rows = db.query(GroupSettlement, from_user, to_user).join(
        from_user,
        GroupSettlement.from_user_id == from_user.id
    ).join(
        to_user,
        GroupSettlement.to_user_id == to_user.id
    ).filter(
        GroupSettlement.group_id == group_id
    ).order_by(
        GroupSettlement.created_at.desc()
    ).all()

    return [
        {
            "id": settlement.id,
            "group_id": settlement.group_id,
            "from_user_id": str(settlement.from_user_id),
            "to_user_id": str(settlement.to_user_id),
            "from_user_name": payer.name,
            "to_user_name": receiver.name,
            "amount": float(settlement.amount),
            "created_at": settlement.created_at,
        }
        for settlement, payer, receiver in rows
    ]


@router.post("/{group_id}/settlements", response_model=GroupSettlementResponse)
def create_group_settlement(
    group_id: int,
    payload: GroupSettlementCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if payload.from_user_id == payload.to_user_id:
        raise HTTPException(status_code=400, detail="Payer and receiver cannot be the same")

    if payload.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    try:
        from_user_uuid = uuid.UUID(payload.from_user_id)
        to_user_uuid = uuid.UUID(payload.to_user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user id format")

    participants = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id.in_([from_user_uuid, to_user_uuid])
    ).all()
    if len(participants) != 2:
        raise HTTPException(status_code=400, detail="Both users must be members of the group")

    if str(current_user.id) not in {payload.from_user_id, payload.to_user_id} and group.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to record this settlement")

    from_user = db.query(User).filter(User.id == from_user_uuid).first()
    to_user = db.query(User).filter(User.id == to_user_uuid).first()
    if not from_user or not to_user:
        raise HTTPException(status_code=404, detail="User not found")

    settlement = GroupSettlement(
        group_id=group_id,
        from_user_id=from_user_uuid,
        to_user_id=to_user_uuid,
        amount=payload.amount,
    )
    db.add(settlement)
    db.commit()
    db.refresh(settlement)

    return {
        "id": settlement.id,
        "group_id": settlement.group_id,
        "from_user_id": str(settlement.from_user_id),
        "to_user_id": str(settlement.to_user_id),
        "from_user_name": from_user.name,
        "to_user_name": to_user.name,
        "amount": float(settlement.amount),
        "created_at": settlement.created_at,
    }


@router.delete("/{group_id}/expenses/{expense_id}")
def delete_group_expense(
    group_id: int,
    expense_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    expense = db.query(GroupExpense).filter(
        GroupExpense.id == expense_id,
        GroupExpense.group_id == group_id
    ).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Group expense not found")

    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    membership = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="You are not a member of this group")

    # Creator can delete any group expense; payer can delete their own expense.
    if group.created_by != current_user.id and expense.paid_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to delete this expense")

    db.query(GroupExpenseSplit).filter(GroupExpenseSplit.expense_id == expense.id).delete(synchronize_session=False)
    db.delete(expense)
    db.commit()

    return {"message": "Group expense deleted successfully"}