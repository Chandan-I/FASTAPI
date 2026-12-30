from pydantic import BaseModel, EmailStr, ConfigDict, Field
from enum import Enum

class UsersResponse(BaseModel):
    id : int
    name : str
    email : EmailStr
    model_config = ConfigDict(from_attributes=True)

class UsersCreate(BaseModel):
    name : str
    email : EmailStr
    password : str

class ProductsResponse(BaseModel):
    id : int
    name : str
    stock : int
    price : float
    model_config = ConfigDict(from_attributes=True)

class ProductsCreate(BaseModel):
    name : str
    stock : int
    price : float

class OrderStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    cancelled = "cancelled"
    delivered = "delivered"

class OrderItemsResponse(BaseModel):
    order_id : int
    product_id : int
    quantity : int
    price : float
    model_config = ConfigDict(from_attributes=True)

class OrderItemsCreate(BaseModel):
    product_id : int
    quantity : int = Field(gt=0)

class OrdersResponse(BaseModel):
    id : int
    user_id : int
    total_price : float
    status : OrderStatus
    model_config = ConfigDict(from_attributes=True)

class OrdersCreate(BaseModel):
    user_id : int
    items : list[OrderItemsCreate]

