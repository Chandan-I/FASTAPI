from pydantic import BaseModel, ConfigDict

class Employee(BaseModel):

    id: int
    name: str
    email: str
    department: str
    salary: float
    experience: int
    # Configure Pydantic model behavior
    model_config = ConfigDict(
        # Allow Pydantic to create an Employee model
        # directly from an object's attributes
        from_attributes=True
        )