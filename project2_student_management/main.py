from fastapi import FastAPI, HTTPException, Depends
import database_model
from database_configuration import engine, session
from sqlalchemy.orm import Session # type: ignore
import database_model
from models import Student

app = FastAPI()

database_model.Base.metadata.create_all(bind = engine)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def health():
    return "OK"

@app.get("/students", response_model=list[Student])
def get_all_students(db : Session = Depends(get_db)):
    return db.query(database_model.Student).all()

@app.get("/students/{id}", response_model = Student)
def get_student_by_id(id: int, db: Session = Depends(get_db)):
    student = db.query(database_model.Student).filter(database_model.Student.id == id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    return student

@app.post("/student", response_model=Student)
def add_student(student: Student, db: Session = Depends(get_db)):
    new_student = database_model.Student(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

@app.put("/student/{id}", response_model=Student)
def update_student(id: int,  student: Student, db: Session = Depends(get_db)):
    existing_student = db.query(database_model.Student).filter(database_model.Student.id == id).first()
    if not existing_student:
        raise HTTPException(status_code=404, detail="Student not found")
    existing_student.id = student.id
    existing_student.name = student.name
    existing_student.age = student.age
    existing_student.email = student.email
    existing_student.course = student.course
    existing_student.marks = student.marks

    db.commit()
    db.refresh(existing_student)
    return existing_student

@app.delete("/student/{id}", response_model=Student)
def delete_student(id: int, db: Session = Depends(get_db)):
    student = db.query(database_model.Student).filter(database_model.Student.id == id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found!")
    db.delete(student)
    db.commit()
    return student