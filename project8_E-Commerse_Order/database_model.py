from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Float, Integer, ForeignKey, Enum
from database_configuration import Base
from models import OrderStatus

class Users(Base):
    __tablename__ = "users_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    name : Mapped[str] = mapped_column(String)
    email : Mapped[str] = mapped_column(String, unique = True, nullable = False)
    password : Mapped[str] = mapped_column(String)

    orders : Mapped[list["Orders"]] = relationship(back_populates = "user")


class Products(Base):
    __tablename__ = "products_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    name : Mapped[str] = mapped_column(String)
    price : Mapped[float] = mapped_column(Float)
    stock : Mapped[int] = mapped_column(Integer)

    order_items : Mapped[list["OrderItems"]] = relationship(back_populates = "product")


class Orders(Base):
    __tablename__ = "orders_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey("users_table.id"))
    total_price : Mapped[float] = mapped_column(Float)
    status : Mapped[OrderStatus] = mapped_column(Enum(OrderStatus), default = OrderStatus.pending)

    user : Mapped["Users"] = relationship(back_populates = "orders")
    order_items : Mapped[list["OrderItems"]] = relationship(back_populates = "order")


class OrderItems(Base):
    __tablename__ = "order_item_table"
    id : Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    order_id : Mapped[int] = mapped_column(Integer, ForeignKey("orders_table.id"))
    product_id : Mapped[int] = mapped_column(Integer, ForeignKey("products_table.id"))
    quantity : Mapped[int] = mapped_column(Integer)
    price : Mapped[float] = mapped_column(Float)

    order : Mapped["Orders"] = relationship(back_populates = "order_items")
    product : Mapped["Products"] = relationship(back_populates = "order_items")