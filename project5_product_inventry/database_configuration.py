from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine

url = "postgresql://postgres:Chandan%407@localhost:5432/Learning"

engine = create_engine(url)

session = sessionmaker(autocommit = False, autoflush = False, bind = engine)

Base = declarative_base()