from database_configuration import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float, ForeignKey, UniqueConstraint

# Student table
class Student(Base):
    __tablename__ = "students"

    # Primary key: uniquely identifies each student
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Student's name
    name: Mapped[str] = mapped_column(String)

    # Student's email (duplicate emails are not allowed)
    email: Mapped[str] = mapped_column(String, unique=True)

    # Creates a relationship with the Enrollment class.
    # "Enrollment" is the name of the class (capital E).
    # back_populates="student" refers to the relationship
    # attribute named 'student' inside the Enrollment class.
    enrollments = relationship("Enrollment", back_populates="student")


# Course table
class Course(Base):
    __tablename__ = "courses"

    # Primary key: uniquely identifies each course
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Course title
    title: Mapped[str] = mapped_column(String)

    # Course duration
    duration: Mapped[int] = mapped_column(Integer)

    # Course price
    price: Mapped[float] = mapped_column(Float)

    # Creates a relationship with the Enrollment class.
    # "Enrollment" is the name of the class (capital E).
    # back_populates="course" refers to the relationship
    # attribute named 'course' inside the Enrollment class.
    enrollments = relationship("Enrollment", back_populates="course")


# Enrollment table (Junction / Association table)
class Enrollment(Base):
    __tablename__ = "enrollments"

    # Primary key: uniquely identifies each enrollment
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Foreign key: references the id column of courses table
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))

    # Foreign key: references the id column of students table
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))

    # Creates a relationship with the Student class.
    # "Student" is the name of the class (capital S).
    # back_populates="enrollments" refers to the relationship
    # attribute named 'enrollments' inside the Student class.
    student = relationship("Student", back_populates="enrollments")

    # Creates a relationship with the Course class.
    # "Course" is the name of the class (capital C).
    # back_populates="enrollments" refers to the relationship
    # attribute named 'enrollments' inside the Course class.
    course = relationship("Course", back_populates="enrollments")

    # Prevent the same student from enrolling in the same course twice
    __table_args__ = (
        UniqueConstraint("student_id", "course_id"),
    )
