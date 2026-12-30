from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


url = "postgresql://postgres:Chandan%407@localhost:5432/LearningProjects"

engine = create_engine(url)

session = sessionmaker(autocommit = False, autoflush = False, bind = engine)

Base = declarative_base()