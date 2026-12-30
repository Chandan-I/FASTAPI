from database_configuration import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, func
from datetime import datetime


class Account(Base):
    __tablename__ = "accounts"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    account_holder : Mapped[str] = mapped_column(String)
    balance : Mapped[float] = mapped_column(Float)

    transaction : Mapped[list["Transaction"]] = relationship(back_populates = "account")

class Transaction(Base):
    __tablename__ = "transactions"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    account_id : Mapped[int] = mapped_column(Integer, ForeignKey("accounts.id", ondelete = "RESTRICTED"))
    transaction_type : Mapped[str] = mapped_column(String)
    amount : Mapped[float] = mapped_column(Float)
    transaction_date : Mapped[datetime] = mapped_column(DateTime(timezone = True), server_default = func.now())

    account : Mapped[Account] = relationship(back_populates = "transaction")