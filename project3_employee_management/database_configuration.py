from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine

url = "postgresql://postgres:Chandan%407@localhost:5432/Learning"

# Create SQLAlchemy engine
# Engine manages connections between our Python application and PostgreSQL
engine = create_engine(url)

session = sessionmaker(autocommit = False, autoflush = False, bind = engine)

# Create a base class for all SQLAlchemy database models
# Every database model will inherit from this Base class
Base = declarative_base()