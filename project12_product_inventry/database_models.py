from database_configuration import Base
from datetime import datetime
from sqlalchemy import String, Integer, Float, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Products(Base):
    __tablename__ = "products_table"
    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name : Mapped[str] = mapped_column(String)
    description : Mapped[str] = mapped_column(String)
    price : Mapped[float] = mapped_column(Float)
    stock_quantity : Mapped[int] = mapped_column(Integer)
    stock_record : Mapped[list["StockRecords"]] = relationship(back_populates="products")

class Suppliers(Base):
    __tablename__ = "suppliers_table"
    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name : Mapped[str] = mapped_column(String)
    email : Mapped[str] = mapped_column(String, unique=True)
    phone : Mapped[str] = mapped_column(String)
    stock_record : Mapped[list[StockRecords]] = relationship(back_populates="suppliers")

class StockRecords(Base):
    __tablename__ = "stock_records_table"
    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_id : Mapped[int] = mapped_column(Integer, ForeignKey("products_table.id"))
    supplier_id : Mapped[int | None] = mapped_column(Integer, ForeignKey("suppliers_table.id"), nullable=True)
    quantity : Mapped[int] = mapped_column(Integer)
    type : Mapped[str] = mapped_column(String)
    created_at : Mapped[datetime] = mapped_column(DateTime)
    products : Mapped["Products"] = relationship(back_populates="stock_record")
    suppliers : Mapped["Suppliers"] = relationship(back_populates="stock_record")