from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
class CreateUser(BaseModel):
    username : str
    email : EmailStr
    password : str = Field(min_length=8)
class ResponseUser(BaseModel):
    id : int
    username : str
    email : EmailStr
    created_at : datetime
    model_config = ConfigDict(from_attributes=True)
class Login(BaseModel):
    email : EmailStr
    password : str