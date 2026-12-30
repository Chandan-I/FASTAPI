from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from enum import Enum
class CreateProducts(BaseModel):
    name : str
    description : str
    price : float
    stock_quantity : int
class ResponseProducts(BaseModel):
    id : int
    name : str
    description : str
    price : float
    stock_quantity : int
    model_config = ConfigDict(from_attributes = True)   

class CreateSuppliers(BaseModel):
    name : str
    email : EmailStr
    phone : str
class ResponseSuppliers(BaseModel):
    id : int
    name : str
    email : EmailStr
    phone : str
    model_config = ConfigDict(from_attributes=True)

class CreateStockIn(BaseModel):
    product_id : int
    supplier_id : int
    quantity : int
class CreateStockOut(BaseModel):
    product_id : int
    quantity : int
class ResponseStockRecords(BaseModel):
    id : int
    product_id : int
    supplier_id : int | None
    quantity : int
    type : str
    created_at : datetime
    model_config = ConfigDict(from_attributes=True)