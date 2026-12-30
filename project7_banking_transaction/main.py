from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database_configuration import engine, session
from sqlalchemy.exc import SQLAlchemyError
import database_model
from models import AccountsResponse, AccountCreate, TransactionCreate, TransactionResponse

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

@app.post("/accounts", response_model=AccountsResponse)
def add_account(account: AccountCreate, db: Session = Depends(get_db)):
    new_account = database_model.Account(**account.model_dump())
    if new_account.balance < 0:
        raise HTTPException(status_code=400, detail="Amount cannot be negative")
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account

@app.post("/accounts/{account_id}/deposit", response_model=AccountsResponse)
def deposit(deposit_amount: float, account_id: int, db: Session = Depends(get_db)):
    existing_account = db.query(database_model.Account).filter(database_model.Account.id == account_id).first()
    if not existing_account:
        raise HTTPException(status_code=404, detail="Account not found")
    if deposit_amount <= 0:
        raise HTTPException(status_code=400, detail="Invalid deposit amount")
    existing_account.balance += deposit_amount
    new_transaction = database_model.Transaction(
                                                account_id=account_id,
                                                transaction_type="deposit",
                                                amount=deposit_amount
                                                )
    try:
        db.add(new_transaction)
        db.commit()
        db.refresh(existing_account)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Transaction failed")
    return existing_account

@app.post("/accounts/{account_id}/withdrawal")
def withdraw_amount(account_id: int, amount: float, db: Session = Depends(get_db)):
    existing_account = db.query(database_model.Account).filter(database_model.Account.id == account_id).first()
    if not existing_account:
        raise HTTPException(status_code=404, detail="Account not found")
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Invalid amount")
    if amount > existing_account.balance:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    existing_account.balance -= amount
    new_transaction = database_model.Transaction(
                                                account_id=account_id,
                                                transaction_type="withdraw",
                                                amount=amount
                                                )
    try:
        db.add(new_transaction)
        db.commit()
        db.refresh(existing_account)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Transaction failed")
    return existing_account

@app.post("/accounts/{sender_id}/{receiver_id}/transfer", response_model=list[TransactionResponse])
def account_transfer(sender_id: int, receiver_id: int, amount: float, db: Session = Depends(get_db)):
    sender_account = db.query(database_model.Account).filter(database_model.Account.id == sender_id).first()
    if not sender_account:
        raise HTTPException(status_code=404,detail="Sender's account not found")
    receiver_account = db.query(database_model.Account).filter(database_model.Account.id == receiver_id).first()
    if not receiver_account:
        raise HTTPException(status_code=404,detail="Receiver's account not found")
    if sender_id == receiver_id:
        raise HTTPException(status_code=400, detail="Cannot transfer to the same account")
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Invalid amount")
    if amount > sender_account.balance:
        raise HTTPException(status_code=400, detail="Insufficient amount")
    sender_account.balance -= amount
    receiver_account.balance += amount
    sender_transaction = database_model.Transaction(
                                                    account_id = sender_id,
                                                    transaction_type = "transfer_sent",
                                                    amount = amount
    )
    receiver_transaction = database_model.Transaction(
                                                    account_id = receiver_id,
                                                    transaction_type = "transfer_received",
                                                    amount = amount
    )

    try:
        db.add(sender_transaction)
        db.add(receiver_transaction)
        db.commit()
        db.refresh(sender_transaction)
        db.refresh(receiver_transaction)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Transaction Failed")
    return [sender_transaction, receiver_transaction]

@app.get("/transactions", response_model=list[TransactionResponse])
def transaction_history(db: Session = Depends(get_db)):
    return db.query(database_model.Transaction).all()
