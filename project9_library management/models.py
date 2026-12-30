from pydantic import BaseModel, ConfigDict, EmailStr, Field
from datetime import datetime
from enum import Enum

class UsersResponse(BaseModel):
    id : int
    name : str
    email : EmailStr
    model_config = ConfigDict(from_attributes = True)

class UsersCreate(BaseModel):
    name : str
    email : EmailStr

class BooksResponse(BaseModel):
    id : int
    title : str
    author : str
    total_copies : int
    available_copies : int
    model_config = ConfigDict(from_attributes=True)

class BooksCreate(BaseModel):
    title : str
    author : str
    total_copies : int = Field(gt = 0)
    available_copies : int = Field(gt = 0)

class Status(str, Enum):
    borrowed = "borrowed"
    returned = "returned"

class BorrowRecordResponse(BaseModel):
    id : int
    user_id : int
    book_id : int
    borrow_date : datetime
    return_date : datetime | None = None
    status : Status
    model_config = ConfigDict(from_attributes=True)

class BorrowRecordCreate(BaseModel):
    user_id : int
    book_id : int