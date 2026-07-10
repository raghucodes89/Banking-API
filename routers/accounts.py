from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models import Account, AccountStatus
from schemas import (
    AccountCreate, AccountOut, AccountStatusOut,
    AmountRequest, TransferRequest, MessageResponse,
)
from utils import generate_ifsc_code

router = APIRouter(prefix="/accounts", tags=["Accounts"])


async def _get_account_or_404(account_number: str, db: AsyncSession) -> Account:
    result = await db.execute(select(Account).where(Account.account_number == account_number))
    account = result.scalar_one_or_none()
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return account


@router.post("", response_model=AccountOut, status_code=status.HTTP_201_CREATED)
async def create_account(payload: AccountCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(
        select(Account).where(Account.account_number == payload.account_number)
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account number already exists",
        )

    account = Account(
        account_number=payload.account_number,
        account_holder=payload.account_holder,
        mobile_number=payload.mobile_number,
        email=payload.email,
        account_type=payload.account_type,
        branch=payload.branch,
        ifsc_code=generate_ifsc_code(payload.branch),
        balance=payload.balance,
    )
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


@router.get("", response_model=list[AccountOut])
async def view_all_accounts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account))
    return result.scalars().all()


@router.post("/transfer", response_model=MessageResponse)
async def transfer(payload: TransferRequest, db: AsyncSession = Depends(get_db)):
    if payload.source_account_number == payload.target_account_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and target account cannot be the same",
        )

    source = await _get_account_or_404(payload.source_account_number, db)
    target = await _get_account_or_404(payload.target_account_number, db)

    if source.account_status != AccountStatus.ACTIVE or target.account_status != AccountStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or both accounts are not active",
        )

    if payload.amount > source.balance:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient balance")

    source.balance -= payload.amount
    target.balance += payload.amount
    source.transaction_count += 1
    target.transaction_count += 1

    await db.commit()
    return MessageResponse(
        detail=f"Transferred {payload.amount} to {target.account_holder}",
        balance=source.balance,
    )


@router.get("/{account_number}", response_model=AccountOut)
async def search_account(account_number: str, db: AsyncSession = Depends(get_db)):
    return await _get_account_or_404(account_number, db)


@router.get("/{account_number}/status", response_model=AccountStatusOut)
async def show_account_status(account_number: str, db: AsyncSession = Depends(get_db)):
    account = await _get_account_or_404(account_number, db)
    return AccountStatusOut(account_number=account.account_number, account_status=account.account_status)


@router.post("/{account_number}/deposit", response_model=MessageResponse)
async def deposit(account_number: str, payload: AmountRequest, db: AsyncSession = Depends(get_db)):
    account = await _get_account_or_404(account_number, db)

    if account.account_status != AccountStatus.ACTIVE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account is not active")

    account.balance += payload.amount
    account.transaction_count += 1
    await db.commit()
    return MessageResponse(detail=f"Deposited {payload.amount}", balance=account.balance)


@router.post("/{account_number}/withdraw", response_model=MessageResponse)
async def withdraw(account_number: str, payload: AmountRequest, db: AsyncSession = Depends(get_db)):
    account = await _get_account_or_404(account_number, db)

    if account.account_status != AccountStatus.ACTIVE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account is not active")

    if payload.amount > account.balance:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient balance")

    account.balance -= payload.amount
    account.transaction_count += 1
    await db.commit()
    return MessageResponse(detail=f"Withdrew {payload.amount}", balance=account.balance)