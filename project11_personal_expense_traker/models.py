from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
class ResponseUsers(BaseModel):
    id : int
    name : str
    email : EmailStr
    model_config  = ConfigDict(from_attributes=True)
class CreateUsers(BaseModel):
    name : str
    email : EmailStr

class ResponseCategories(BaseModel):
    id : int
    name : str
    type : str
    model_config = ConfigDict(from_attributes=True)
class CreateCategories(BaseModel):
    name : str
    type : str

class ResponseTransactions(BaseModel):
    id : int
    user_id : int
    category_id : int
    amount : float
    type : str
    description : str
    transaction_date : datetime
    model_config = ConfigDict(from_attributes=True)
class CreateTransactions(BaseModel):
    category_id : int
    amount : float
    type : str
    description : str
    transaction_date : datetime | None