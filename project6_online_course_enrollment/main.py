from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database_configuration import session, engine
import database_model
from models import StudentCreate, StudentResponse
from models import CourseCreate, CourseResponse, EnrollmentCreate, EnrollmentResponse

database_model.Base.metadata.create_all(bind = engine)
app = FastAPI()

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def health():
    return "OK"

@app.post("/students", response_model=StudentResponse)
def create_student(student : StudentCreate, db : Session = Depends(get_db)):
    new_student = database_model.Student(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

@app.post("/courses", response_model=CourseResponse)
def add_course(course : CourseCreate, db : Session = Depends(get_db)):
    new_course = database_model.Course(**course.model_dump())
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course

@app.post("/enrollments", response_model=EnrollmentResponse)
def enroll_student(enroll : EnrollmentCreate, db : Session = Depends(get_db)):
    student = db.query(database_model.Student).filter(database_model.Student.id == enroll.student_id).first()
    if not student:
        raise HTTPException(status_code=404, details="Student not found")
    course = db.query(database_model.Course).filter(database_model.Course.id == enroll.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    existing_enrollment = db.query(database_model.Enrollment).filter(
        database_model.Enrollment.student_id == enroll.student_id,
        database_model.Enrollment.course_id == enroll.course_id
        ).first()
    if existing_enrollment:
        raise HTTPException(status_code=400, detail="Student already enrolled this course")
    new_enrollment = database_model.Enrollment(**enroll.model_dump())
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    return new_enrollment

@app.get("/students/{student_id}/courses", response_model=list[CourseResponse])
def get_student_courses(student_id : int, db : Session = Depends(get_db)):
    student = db.query(database_model.Student).filter(database_model.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    enrollments = student.enrollments
    courses = [enrollment.course for enrollment in enrollments]
    return courses

@app.get("/courses/{course_id}/students", response_model=list[StudentResponse])
def get_courses_student(course_id : int, db : Session = Depends(get_db)):
    course = db.query(database_model.Course).filter(database_model.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    enrollments = course.enrollments
    students = [enrollment.student for enrollment in enrollments]
    return students