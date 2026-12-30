from pydantic import BaseModel, ConfigDict


class Book(BaseModel):
    id: int
    title: str
    author: str
    category: str
    price: float
    available_copies: int

    model_config = ConfigDict(from_attributes=True)
