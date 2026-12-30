from database_configuration import Base
from sqlalchemy import String, Integer, ForeignKey, DateTime
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Users(Base):
    __tablename__ = "user_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    name : Mapped[str] = mapped_column(String)
    email : Mapped[str] = mapped_column(String, unique = True)
    borrow_book : Mapped[list["BorrowRecords"]] = relationship(back_populates = "user")

class Books(Base):
    __tablename__ = "book_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    title : Mapped[str] = mapped_column(String)
    author : Mapped[str] = mapped_column(String)
    total_copies : Mapped[int] = mapped_column(Integer)
    available_copies : Mapped[int] = mapped_column(Integer)
    borrow_book : Mapped[list["BorrowRecords"]] = relationship(back_populates = "book")

class BorrowRecords(Base):
    __tablename__ = "borrow_record_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey("user_table.id"))
    book_id : Mapped[int] = mapped_column(Integer, ForeignKey("book_table.id"))
    borrow_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    return_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String, default="borrowed")
    
    user : Mapped["Users"] = relationship(back_populates = "borrow_book")
    book : Mapped["Books"] = relationship(back_populates = "borrow_book")
