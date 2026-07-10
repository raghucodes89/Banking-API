import enum
from datetime import datetime,timezone
from sqlalchemy import String, Float, Integer, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class AccountType(str, enum.Enum):
    SAVINGS = "savings"
    CURRENT = "current"

class AccountStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    account_number: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)   
    account_holder: Mapped[str] = mapped_column(String(100),nullable=False)
    mobile_number: Mapped[str] = mapped_column(String(15),nullable=False)
    email:Mapped[str] = mapped_column(String(120), nullable=False)
    account_type: Mapped[AccountType] = mapped_column(Enum(AccountType, name="account_type_enum"), default=AccountType.SAVINGS, nullable=False)
    branch: Mapped[str] = mapped_column(String(100), nullable=False)
    ifsc_code: Mapped[str] = mapped_column(String(15), nullable=False)
    balance: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    transaction_count: Mapped[int]=mapped_column(Integer, default=0, nullable=False)
    account_status: Mapped[AccountStatus] = mapped_column(Enum(AccountStatus, name="account_status_enum"), default=AccountStatus.ACTIVE, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda:datetime.now(timezone.utc))

