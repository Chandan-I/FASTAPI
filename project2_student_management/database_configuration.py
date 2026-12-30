from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine

db_url = "postgresql://postgres:Chandan%407@localhost:5432/student_management_learning"

engine = create_engine(db_url)

session = sessionmaker(autocommit = False, autoflush = False, bind = engine)

Base = declarative_base()