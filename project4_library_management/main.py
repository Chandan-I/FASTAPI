import database_model
from database_configuration import engine, session
from fastapi import FastAPI, Depends, HTTPException
from models import Book
from sqlalchemy.orm import Session

app = FastAPI()
database_model.Base.metadata.create_all(bind=engine)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def health():
    return "OK"

@app.post("/book", response_model=Book)
def add_book(book: Book, db:Session = Depends(get_db)):
    new_book = database_model.Book(**book.model_dump())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

@app.get("/book", response_model=list[Book])
def get_all_book(db: Session = Depends(get_db)):
    return db.query(database_model.Book).all()

@app.get("/book/{id}", response_model=Book)
def get_book_by_id(id: int, db: Session = Depends(get_db)):
    book = db.query(database_model.Book).filter(database_model.Book.id == id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.put("/book/{id}", response_model=Book)
def update_book(id: int, book: Book, db:Session=Depends(get_db)):
    existing_book = db.query(database_model.Book).filter(database_model.Book.id == id).first()
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    existing_book.title = book.title
    existing_book.author = book.author
    existing_book.category = book.category
    existing_book.price = book.price
    existing_book.available_copies = book.available_copies
    db.commit()
    db.refresh(existing_book)
    return existing_book

@app.delete("/book/{id}", response_model=Book)
def delete_book_by_id(id: int, db:Session = Depends(get_db)):
    existing_book = db.query(database_model.Book).filter(database_model.Book.id == id).first()
    if not existing_book:
        raise HTTPException(status_code=404 , detail="Book not found")
    db.delete(existing_book)
    db.commit()
    return existing_book

@app.get("/book/author/{author}", response_model=list[Book])
def search_book_by_author(author: str, db:Session = Depends(get_db)):
    existing_book = db.query(database_model.Book).filter(database_model.Book.author == author.title()).all()
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    return existing_book

@app.get("/book/category/{category}", response_model=list[Book])
def search_book_by_category(category: str, db: Session = Depends(get_db)):
    existing_book = db.query(database_model.Book).filter(database_model.Book.category == category.title()).all()
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    return existing_book

@app.put("/book/available_copies/{id}", response_model=Book)
def update_available_copies(id: int, available_copies: int, db: Session = Depends(get_db)):
    existing_book = db.query(database_model.Book).filter(database_model.Book.id == id).first()
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    if available_copies < 0:
        raise HTTPException(status_code=400, detail="Available copies cannot be negative")
    existing_book.available_copies = available_copies
    db.commit()
    db.refresh(existing_book)
    return existing_book