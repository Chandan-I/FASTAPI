from fastapi import FastAPI, Depends, HTTPException
from models import ResponseCategories, ResponseTransactions, ResponseUsers
from models import CreateCategories, CreateTransactions, CreateUsers
from database_configuration import session, engine
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import database_model

database_model.Base.metadata.create_all(bind = engine)
def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

app = FastAPI()

@app.get("/")
def health():
    return "OK"

@app.post("/users", response_model=ResponseUsers)
def create_users(user: CreateUsers, db: Session = Depends(get_db)):
    new_user = database_model.Users(**user.model_dump())
    # check is user already exist
    if db.query(database_model.Users).filter(database_model.Users.email == new_user.email).first():
        raise HTTPException(status_code=409, detail="User already registered.")
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.get("/users", response_model=list[ResponseUsers])
def fetch_all_users(db: Session = Depends(get_db)):
    return db.query(database_model.Users).all()

@app.post("/categories", response_model=ResponseCategories)
def create_categories(category: CreateCategories, db: Session = Depends(get_db)):
    new_category = database_model.Categories(**category.model_dump())
    if db.query(database_model.Categories).filter(
        database_model.Categories.name == new_category.name,
        database_model.Categories.type == new_category.type
        ).first():
        raise HTTPException(status_code=409, detail="category already exists")
    try:
        db.add(new_category)
        db.commit()
        db.refresh(new_category)
        return new_category
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.get("/categories", response_model=list[ResponseCategories])
def get_categories(db: Session = Depends(get_db)):
    return db.query(database_model.Categories).all()

@app.get("/categories/{categories_id}", response_model=ResponseCategories)
def get_categories(categories_id: int, db: Session = Depends(get_db)):
    category = db.query(database_model.Categories).filter(database_model.Categories.id == categories_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@app.post("/users/{user_id}/transactions", response_model=ResponseTransactions)
def add_transactions(user_id: int, transaction: CreateTransactions, db: Session=Depends(get_db)):
    # check user
    if not db.query(database_model.Users).filter(database_model.Users.id == user_id).first():
        raise HTTPException(status_code=404, detail="User not found")
    new_transaction = database_model.Transactions(**transaction.model_dump(), user_id = user_id)
    # check category
    if not db.query(database_model.Categories).filter(database_model.Categories.id == new_transaction.category_id).first():
        raise HTTPException(status_code=404, detail="category not found")
    # check transaction and category type are same
    if not db.query(database_model.Categories).filter(
        database_model.Categories.id == new_transaction.category_id,
        database_model.Categories.type == new_transaction.type
        ).first():
        raise HTTPException(status_code=400, detail="Category type mismatch")
    try:
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)
        return new_transaction
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.put("/users/{user_id}/transactions/{transaction_id}", response_model=ResponseTransactions)
def update_users_transactions(user_id: int, transaction_id: int, transaction: CreateTransactions, db: Session=Depends(get_db)):
    # check user
    if not db.query(database_model.Users).filter(database_model.Users.id == user_id).first():
        raise HTTPException(status_code=404, detail="User not found")
    # check transaction
    old_transaction = db.query(database_model.Transactions).filter(
        database_model.Transactions.id == transaction_id,
        database_model.Transactions.user_id == user_id
        ).first()
    if old_transaction:
        updated_transaction = database_model.Transactions(**transaction.model_dump())
        old_transaction.amount = updated_transaction.amount
        old_transaction.description = updated_transaction.description
        old_transaction.type = updated_transaction.type
        try:
            db.commit()
            db.refresh(old_transaction)
            return old_transaction
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Database integrity error")
    else:
        raise HTTPException(status_code=404, detail="Transaction not found")

@app.delete("/users/{user_id}/transactions/{transaction_id}")
def delete_users_transactions(user_id: int, transaction_id: int, db: Session=Depends(get_db)):
    # check user
    if not db.query(database_model.Users).filter(database_model.Users.id == user_id).first():
        raise HTTPException(status_code=404, detail="User not found")
    # check transaction
    old_transaction = db.query(database_model.Transactions).filter(
        database_model.Transactions.id == transaction_id,
        database_model.Transactions.user_id == user_id
        ).first()
    if old_transaction:
        try:
            db.delete(old_transaction)
            db.commit()
            return "Transaction deleted successfully"
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=404, detail="User not found")
    else:
        raise HTTPException(status_code=404, detail="Transaction not found")

@app.get("/users/{user_id}/transactions", response_model=list[ResponseTransactions])
def get_users_transaction(
    user_id: int,
    type: str | None = None,
    category_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db)
):
    # Check user
    user = db.query(database_model.Users).filter(
        database_model.Users.id == user_id
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Validate dates
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=400, detail="Invalid date range")
    # Get this user's transactions
    query = db.query(database_model.Transactions).filter(
        database_model.Transactions.user_id == user_id
    )
    # Apply filters only when provided
    if type:
        query = query.filter(database_model.Transactions.type == type)
    if category_id:
        query = query.filter(database_model.Transactions.category_id == category_id)
    if start_date:
        query = query.filter(database_model.Transactions.transaction_date >= start_date)
    if end_date:
        query = query.filter(database_model.Transactions.transaction_date <= end_date)
    return query.all()

@app.get("/users/{user_id}/summary")
def get_users_summary(user_id: int, db: Session=Depends(get_db)):
    # check users
    user = db.query(database_model.Users).filter(database_model.Users.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="users not found")
    income = 0
    transactions = db.query(database_model.Transactions).filter(database_model.Transactions.user_id == user_id).all()
    for transaction in transactions:
        if transaction.type == "income":
            income += transaction.amount
    expense = 0
    for transaction in transactions:
        if transaction.type == "expense":
            expense += transaction.amount
    balance = income - expense
    return {
    "user_id": user_id,
    "total_income": income,
    "total_expense": expense,
    "balance": balance
}
