from pwdlib import PasswordHash
from fastapi import FastAPI, Depends, HTTPException
from database_configuration import session, engine
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import CreateUser, ResponseUser, Login
import database_models

database_models.Base.metadata.create_all(bind=engine)
app = FastAPI()
def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.post("/users", response_model=ResponseUser)
def register(user: CreateUser, db: Session=Depends(get_db)):
    new_user = database_models.Users(**user.model_dump())
    # check username
    if db.query(database_models.Users).filter(database_models.Users.username == user.username).first():
        raise HTTPException(status_code=409, detail="username already exists")
    if db.query(database_models.Users).filter(database_models.Users.email == user.email).first():
        raise HTTPException(status_code=409, detail="email already exists")
    password_hash = PasswordHash.recommended()
    new_user.password = password_hash.hash(new_user.password)
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="database integrity error")

@app.post("/users/login", response_model=ResponseUser)
def user_login(user: Login, db: Session=Depends(get_db)):
    # check user
    existing_user = db.query(database_models.Users).filter(database_models.Users.email == user.email).first()
    if not existing_user:
        raise HTTPException(status_code=401, detail="Invalid email")
    password_hash = PasswordHash.recommended()
    if not password_hash.verify(user.password, existing_user.password):
        raise HTTPException(status_code=401, detail="Invalid password")
    return existing_user    