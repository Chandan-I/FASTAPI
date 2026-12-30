from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Float
from database_configuration import Base

class Student(Base):
    __tablename__ = "students"

    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    name : Mapped[str] = mapped_column(String)
    age : Mapped[str] = mapped_column(String)
    email : Mapped[str] = mapped_column(String)
    course : Mapped[str] = mapped_column(String)
    marks : Mapped[float] = mapped_column(Float)
