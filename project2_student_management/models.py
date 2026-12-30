from pydantic import BaseModel, ConfigDict

class Student(BaseModel):
    id: int
    name: str
    age: int
    email: str
    course: str
    marks: float

    model_config = ConfigDict(from_attributes=True)