from database_configuration import Base
from sqlalchemy import String, Integer, String, ForeignKey, DateTime, JSON
from datetime import datetime
from sqlalchemy.orm import relationship, Mapped, mapped_column

class Student(Base):
    __tablename__ = "student_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    name : Mapped[str] = mapped_column(String)
    email : Mapped[str] = mapped_column(String, unique = True)
    department : Mapped[str] = mapped_column(String)
    enrollment : Mapped[list["Enrollment"]] = relationship(back_populates = "student")

class Course(Base):
    __tablename__ = "course_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    title : Mapped[str] = mapped_column(String)
    instructor : Mapped[list[str]] = mapped_column(JSON)
    capacity : Mapped[int] = mapped_column(Integer)
    available_seat : Mapped[int] = mapped_column(Integer)
    enrollment : Mapped[list["Enrollment"]] = relationship(back_populates = "course")

class Enrollment(Base):
    __tablename__ = "enrollment_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    student_id : Mapped[int] = mapped_column(Integer, ForeignKey("student_table.id"))
    course_id : Mapped[int] = mapped_column(Integer, ForeignKey("course_table.id"))
    enrollment_date : Mapped[datetime] = mapped_column(DateTime(timezone = True))
    status : Mapped[str] = mapped_column(String)
    student : Mapped["Student"] = relationship(back_populates = "enrollment")
    course : Mapped["Course"] = relationship(back_populates = "enrollment")