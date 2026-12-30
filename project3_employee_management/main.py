from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import database_model
from database_configuration import Base, session, engine
from models import Employee

app = FastAPI()

# Create database tables if they do not already exist
# Uses the SQLAlchemy models registered with Base.metadata
database_model.Base.metadata.create_all(bind=engine)

def get_db():
    db = session()
    try:
        # yield provides the database session to the API endpoint
        # The endpoint can use this session to execute database queries
        yield db
    finally:
        # Close the database session after the request is completed
        # This runs even if an exception occurs
        db.close()

@app.get("/")
def health():
    return "OK"

@app.get("/employee", response_model=list[Employee])
def get_all_employees(db: Session = Depends(get_db)):
    return db.query(database_model.Employee).all()

@app.get("/employee/{department}", response_model=list[Employee])
def get_employees_by_department(department: str, db: Session = Depends(get_db)):
    employees = db.query(database_model.Employee).filter(database_model.Employee.department == department.upper()).all()
    if not employees:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employees

@app.get("/employee/experience/{experience}", response_model=list[Employee])
def get_employees_by_experience(experience: int, db: Session = Depends(get_db)):
    employees = db.query(database_model.Employee).filter(database_model.Employee.experience >= experience).all()
    if not employees:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employees

@app.put("/employee/{id}", response_model=Employee)
def update_employee_salary(id: int, new_employee: Employee, db: Session = Depends(get_db)):
    employee = db.query(database_model.Employee).filter(database_model.Employee.id == id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    employee.salary = new_employee.salary
    db.commit()
    # Refresh the employee object with the latest database values after commit
    db.refresh(employee)
    return employee