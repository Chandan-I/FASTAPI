from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database_configuration import engine, session
import database_model
from datetime import datetime
from zoneinfo import ZoneInfo
from models import UsersCreate, UsersResponse, BooksCreate, BooksResponse, BorrowRecordResponse, BorrowRecordCreate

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

@app.post("/users", response_model=UsersResponse)
def register_users(user : UsersCreate, db: Session = Depends(get_db)):
    try:
        new_user = database_model.Users(**user.model_dump())
        # Check if user is already registered
        if db.query(database_model.Users).filter(database_model.Users.email == new_user.email).first():
            raise HTTPException(status_code=400, detail="email is already registered")
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

@app.post("/books", response_model=BooksResponse)
def add_book(book: BooksCreate, db: Session = Depends(get_db)):
    try:
        new_book = database_model.Books(**book.model_dump())
        # Check if same book is already added. If added just increase no of copies(total, available)
        existing_book = db.query(database_model.Books).filter(database_model.Books.title == new_book.title, database_model.Books.author == new_book.author).first()
        if existing_book:
            existing_book.total_copies += new_book.total_copies
            existing_book.available_copies += new_book.available_copies
            db.commit()
            db.refresh(existing_book)
            return existing_book
        db.add(new_book)
        db.commit()
        db.refresh(new_book)
        return new_book
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

@app.get("/books", response_model=list[BooksResponse])
def get_books(db: Session = Depends(get_db)):
    return db.query(database_model.Books).filter(database_model.Books.available_copies>0).all()

@app.post("/borrow", response_model=BorrowRecordResponse)
def borrow_book(borrow: BorrowRecordCreate, db: Session = Depends(get_db)):
    # Check user
    user = db.query(database_model.Users).filter(
        database_model.Users.id == borrow.user_id
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Check book
    book = db.query(database_model.Books).filter(
        database_model.Books.id == borrow.book_id
    ).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    # Check existing active borrowing
    existing_borrow = db.query(database_model.BorrowRecords).filter(
        database_model.BorrowRecords.user_id == borrow.user_id,
        database_model.BorrowRecords.book_id == borrow.book_id,
        database_model.BorrowRecords.status == "borrowed"
    ).first()
    if existing_borrow:
        raise HTTPException(status_code=400, detail="Book already borrowed")
    # Check availability
    if book.available_copies <= 0:
        raise HTTPException(status_code=400, detail="Book unavailable")
    # Create borrowing record
    new_borrow = database_model.BorrowRecords(
        user_id=borrow.user_id,
        book_id=borrow.book_id,
        borrow_date=datetime.now(ZoneInfo("Asia/Kolkata")),
        status="borrowed"
    )
    book.available_copies -= 1
    try:
        db.add(new_borrow)
        db.commit()
        db.refresh(new_borrow)
        return new_borrow
    except Exception:
        db.rollback()
        raise

@app.get("/users/{id}/borrowed-book", response_model=list[BorrowRecordResponse])
def user_borrowing_history(user_id: int, db: Session = Depends(get_db)):
    # checking if user exists
    if not db.query(database_model.Users).filter(database_model.Users.id == user_id).first():
        raise HTTPException(status_code=404, detail="User not found")
    # returning all book borrowed by the user
    return db.query(database_model.BorrowRecords).filter(database_model.BorrowRecords.user_id == user_id).all()

@app.put("/borrow/{user_id}/{book_id}/return", response_model=BorrowRecordResponse)
def return_book(user_id: int, book_id: int, db: Session = Depends(get_db)):
    # check if user exist
    user_exist = db.query(database_model.Users).filter(database_model.Users.id == user_id).first()
    if not user_exist:
        raise HTTPException(status_code=404, detail="User not found")
    # check if book exist
    book_exist = db.query(database_model.Books).filter(database_model.Books.id == book_id).first()
    if not book_exist:
        raise HTTPException(status_code=404, detail="Book not found")
    # check if book is borrowed
    borrow_exist = db.query(database_model.BorrowRecords).filter(
        database_model.BorrowRecords.user_id == user_id,
        database_model.BorrowRecords.book_id == book_id,
        database_model.BorrowRecords.status == "borrowed"
    ).first()
    if not borrow_exist:
        raise HTTPException(status_code=404, detail="Book is not borrowed")
    book_exist.available_copies += 1
    borrow_exist.status = "returned"
    borrow_exist.return_date = datetime.now(ZoneInfo("Asia/Kolkata"))
    db.commit()
    db.refresh(borrow_exist)
    return borrow_exist