from pydantic import BaseModel, ConfigDict

class Product(BaseModel):
    id: int
    name: str
    description: str
    price: float
    quantity: int

    model_config = ConfigDict(from_attributes=True)

    # We don't even need the 'constructor', it will be taken care by 'Pydantic' as we inherited 'BaseModel'
    # def __init__(self, id, name, description, price, quantity):
    #     self.id = id
    #     self.name = name
    #     self.description = description
    #     self.price = price
    #     self.quantity = quantity