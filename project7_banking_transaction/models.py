from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime, timezone

class AccountCreate(BaseModel):
    account_holder : str
    balance : float

class AccountsResponse(BaseModel):
    id : int
    account_holder : str
    balance : float

    model_config = ConfigDict(from_attributes=True)

class TransactionCreate(BaseModel):
    account_id : int
    transaction_type : str
    amount : float
    transaction_date : datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TransactionResponse(BaseModel):
    id : int
    account_id : int
    transaction_type : str
    amount : float
    transaction_date : datetime

    model_config = ConfigDict(from_attributes=True)