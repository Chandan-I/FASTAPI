from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import Integer, String, DateTime
from datetime import datetime, timezone

Base = declarative_base()

class Users(Base):
    __tablename__ = "user_authentication_table"
    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username : Mapped[str] = mapped_column(String, unique=True)
    email : Mapped[str] = mapped_column(String, unique=True)
    password : Mapped[str] = mapped_column(String)
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default = lambda : datetime.now(timezone.utc)     
    )