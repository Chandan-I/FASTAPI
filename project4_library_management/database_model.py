from database_configuration import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Float

class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    title: Mapped[str] = mapped_column(String)
    author: Mapped[str] = mapped_column(String)
    category: Mapped[str] = mapped_column(String)
    price: Mapped[float] = mapped_column(Float)
    available_copies: Mapped[int] = mapped_column(Integer)
