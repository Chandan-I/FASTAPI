from fastapi import FastAPI, Depends, HTTPException
from models import CreateCourse, CreateEnrollment, CreateStudent
from models import ResponseCourse, ResponseEnrollment, ResponseStudent
from sqlalchemy.exc import IntegrityError
import database_model
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from database_configuration import session, engine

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

@app.post("/students")
def register_student(student: CreateStudent, db: Session = Depends(get_db)):
    new_student = database_model.Student(**student.model_dump())
    # check if student is already registered
    if db.query(database_model.Student).filter(database_model.Student.email == new_student.email).first():
        raise HTTPException(status_code=409, detail="Student already registered")
    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)
        return new_student
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")
    
@app.get("/students", response_model=list[ResponseStudent])
def fetch_students(db: Session = Depends(get_db)):
    students = db.query(database_model.Student).all()
    if not students:
        raise HTTPException(status_code=404, detail="No students registered")
    return students
    
@app.post("/courses", response_model=ResponseCourse)
def create_course(course: CreateCourse, db: Session = Depends(get_db)):
    new_course = database_model.Course(**course.model_dump())
    if db.query(database_model.Course).filter(database_model.Course.title == new_course.title).first():
        raise HTTPException(status_code=409, detail="Course already exist")
    try:
        db.add(new_course)
        db.commit()
        db.refresh(new_course)
        return new_course
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.get("/courses")
def fetch_courses(db: Session = Depends(get_db)):
    return db.query(database_model.Course).all()
    
@app.post("/enrollments", response_model=ResponseEnrollment)
def enroll_course(enroll: CreateEnrollment, db: Session = Depends(get_db)):
    # check student availability
    student = db.query(database_model.Student).filter(database_model.Student.id == enroll.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    # check course availability
    course = db.query(database_model.Course).filter(database_model.Course.id == enroll.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    # checking for duplicate enrollment
    enrolled = db.query(database_model.Enrollment).filter(
        database_model.Enrollment.student_id == enroll.student_id,
        database_model.Enrollment.course_id == enroll.course_id,
        database_model.Enrollment.status == "active"
        ).first()
    if enrolled:
        raise HTTPException(status_code=409, detail="Student already enrolled this course")
    # checking seat availability
    if course.available_seat <= 0:
        raise HTTPException(status_code=400, detail="Course capacity is full")
    new_enrollment = database_model.Enrollment(
        student_id = enroll.student_id,
        course_id = enroll.course_id,
        enrollment_date = datetime.now(timezone.utc),
        status = "active"
    )
    course.available_seat -= 1
    try:
        db.add(new_enrollment)
        db.commit()
        db.refresh(new_enrollment)
        return new_enrollment
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.put("/enrollments/cancel", response_model=ResponseEnrollment)
def cancel_enrollment(student_id: int, course_id: int, db: Session = Depends(get_db)):
    # check student
    student = db.query(database_model.Student).filter(database_model.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    # check course
    course = db.query(database_model.Course).filter(database_model.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not available")
    # check enrollment
    enrolled = db.query(database_model.Enrollment).filter(
        database_model.Enrollment.course_id == course_id,
        database_model.Enrollment.student_id == student_id,
        database_model.Enrollment.status == "active"
        ).first()
    if not enrolled:
        raise HTTPException(status_code=404, detail="Student enrollment not found")
    enrolled.status = "cancelled"
    course.available_seat += 1
    try:
        db.commit()
        db.refresh(enrolled)
        return enrolled
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.get("/students/{student_id}/courses", response_model=list[ResponseEnrollment])
def get_student_courses(student_id: int, db: Session = Depends(get_db)):
    # check student
    student = db.query(database_model.Student).filter(database_model.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return db.query(database_model.Enrollment).filter(database_model.Enrollment.student_id == student_id).all()

@app.get("/courses/{course_id}/students", response_model=list[ResponseEnrollment])
def get_course_students(course_id: int, db: Session = Depends(get_db)):
    # check course
    course = db.query(database_model.Course).filter(database_model.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return db.query(database_model.Enrollment).filter(database_model.Enrollment.course_id == course_id).all()