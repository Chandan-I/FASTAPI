from pydantic import BaseModel, ConfigDict

class Product(BaseModel):
    id : int
    name : str
    category : str
    price : float
    quantity : int
    supplier : str

    model_config = ConfigDict(from_attributes=True)