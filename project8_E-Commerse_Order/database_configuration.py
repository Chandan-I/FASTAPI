from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


url = "postgresql://postgres:Chandan%407@localhost:5432/E-Commerce"

engine = create_engine(url)

session = sessionmaker(autocommit = False, autoflush = False, bind = engine)

Base = declarative_base()