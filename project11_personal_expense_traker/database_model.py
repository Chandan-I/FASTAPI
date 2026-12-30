from sqlalchemy import String, Integer, Float, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database_configuration import Base
from datetime import datetime

class Users(Base):
    __tablename__ = "users_table"
    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name : Mapped[str] = mapped_column(String)
    email : Mapped[str] = mapped_column(String, unique=True)
    transaction : Mapped[list["Transactions"]] = relationship(back_populates="users")

class Categories(Base):
    __tablename__ = "categories_table"
    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name : Mapped[str] = mapped_column(String)
    type : Mapped[str] = mapped_column(String)
    transaction : Mapped[list["Transactions"]] = relationship(back_populates="categories")

class Transactions(Base):
    __tablename__ = "transaction_table"
    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey("users_table.id"))
    category_id : Mapped[int] = mapped_column(Integer, ForeignKey("categories_table.id"))
    amount : Mapped[float] = mapped_column(Float)
    description : Mapped[str] = mapped_column(String)
    type : Mapped[str] = mapped_column(String)
    transaction_date : Mapped[datetime] = mapped_column(DateTime(timezone=True))
    users : Mapped["Users"] = relationship(back_populates = "transaction")
    categories : Mapped["Categories"] = relationship(back_populates = "transaction")