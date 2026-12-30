from pydantic import BaseModel, ConfigDict, EmailStr

class StudentCreate(BaseModel):
    name : str
    email : EmailStr

class StudentResponse(BaseModel):
    id : int
    name : str
    email : EmailStr

    model_config = ConfigDict(from_attributes=True)

class CourseCreate(BaseModel):
    title : str
    duration : int
    price : float

class CourseResponse(BaseModel):
    id : int
    title : str
    duration : int
    price : float

    model_config = ConfigDict(from_attributes=True)

class EnrollmentCreate(BaseModel):
    course_id : int
    student_id : int

class EnrollmentResponse(BaseModel):
    id : int
    course_id : int
    student_id : int

    model_config = ConfigDict(from_attributes=True)