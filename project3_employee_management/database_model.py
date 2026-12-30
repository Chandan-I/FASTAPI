from database_configuration import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Float 

class Employee(Base):
    # Specify the actual table name in PostgreSQL
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String)
    email: Mapped[str] = mapped_column(String)
    department: Mapped[str] = mapped_column(String)
    salary: Mapped[float] = mapped_column(Float)
    experience: Mapped[int] = mapped_column(Integer)