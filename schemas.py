from pydantic import BaseModel, EmailStr, Field,ConfigDict
from models import AccountType, AccountStatus


class AccountCreate(BaseModel):
    account_number: str= Field(min_length=3, max_length=20)
    account_holder: str= Field(min_length=1, max_length=100)
    mobile_number: str= Field(min_length=10, max_length=15)
    email:EmailStr
    account_type: AccountType = AccountType.SAVINGS
    branch: str=Field(min_length=1, max_length=100)
    balance: float = Field(ge=0.0, description="Initial deposit, must be >= 0")
    

class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    account_number: str
    account_holder: str
    mobile_number:  str
    email: EmailStr
    account_type: AccountType
    branch: str
    ifsc_code: str
    balance: float
    transaction_count: int
    account_status: AccountStatus

class AccountStatusOut(BaseModel):
    account_number: str
    account_status: AccountStatus

class AmountRequest(BaseModel):
    amount: float = Field(gt=0, description="Amount must be greater than zero") 

class TransferRequest(BaseModel):
    source_account_number: str
    target_account_number: str
    amount: float = Field(gt=0)

class MessageResponse(BaseModel):
    detail: str
    balance: float| None = None