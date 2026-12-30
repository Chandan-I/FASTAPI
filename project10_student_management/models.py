from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from enum import Enum

class CreateStudent(BaseModel):
    name : str
    email : EmailStr
    department : str
class ResponseStudent(BaseModel):
    id : int
    name : str
    email : EmailStr
    department : str
    model_config = ConfigDict(from_attributes=True)

class CreateCourse(BaseModel):
    title : str
    instructor : list[str]
    capacity : int
    available_seat : int
class ResponseCourse(BaseModel):
    id : int
    title : str
    instructor : list[str]
    capacity : int
    available_seat : int
    model_config = ConfigDict(from_attributes = True)

class Status(str, Enum):
    active = "active"
    cancelled = "cancelled"
class CreateEnrollment(BaseModel):
    student_id : int
    course_id : int
class ResponseEnrollment(BaseModel):
    id : int
    student_id : int
    course_id : int
    enrollment_date : datetime
    status : Status
    model_config = ConfigDict(from_attributes=True)