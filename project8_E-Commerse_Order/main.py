from database_configuration import session, engine
import database_model
from models import UsersCreate, UsersResponse, OrderItemsCreate, OrderItemsResponse
from models import ProductsCreate, ProductsResponse, OrdersCreate, OrdersResponse

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

database_model.Base.metadata.create_all(bind = engine)
app = FastAPI()

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def health():
    return "OK"

@app.post("/users", response_model=UsersResponse)
def create_users(user: UsersCreate, db: Session = Depends(get_db)):
    new_user = database_model.Users(**user.model_dump())
    existing_user = db.query(database_model.Users).filter(database_model.Users.email == new_user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
@app.post("/product", response_model=ProductsResponse)
def create_product(product: ProductsCreate, db: Session = Depends(get_db)):
    new_product = database_model.Products(**product.model_dump())
    existing_product = db.query(database_model.Products).filter(
        database_model.Products.name == new_product.name,
        database_model.Products.price == new_product.price
        ).first()
    if existing_product:
        existing_product.stock += new_product.stock
        db.commit()
        db.refresh(existing_product)
        return existing_product
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@app.get("/products", response_model=list[ProductsResponse])
def get_all_products(db: Session = Depends(get_db)):
    return db.query(database_model.Products).all()

@app.post("/order", response_model=OrdersResponse)
def create_orders(order: OrdersCreate, db: Session = Depends(get_db)):
    try:
        # checking if user exist
        existing_user = db.query(database_model.Users).filter(
            database_model.Users.id == order.user_id
        ).first()
        if not existing_user:
            raise HTTPException(status_code=404, detail="User not found")
        
        new_order = database_model.Orders(
            user_id = order.user_id,
            total_price = 0
        )
        db.add(new_order)
        db.flush()
        total = 0
        if not order.items:
            raise HTTPException(status_code=400, detail="Order cannot be empty")
        
        for item in order.items:
            # find product
            existing_product = db.query(database_model.Products).filter(database_model.Products.id == item.product_id).first()
            if not existing_product:
                raise HTTPException(status_code=404, detail="Product not found")
            # check stocks
            if existing_product.stock < item.quantity:
                raise HTTPException(status_code=400, detail=f"Insufficient stock for {existing_product.name}")
            # calculate total price
            total += existing_product.price * item.quantity
            # reduce remaining stocks
            existing_product.stock -= item.quantity

            # creating OrderItems record
            new_item = database_model.OrderItems(
                order_id = new_order.id,
                product_id = item.product_id,
                quantity = item.quantity,
                price = existing_product.price
            )
            db.add(new_item)

        new_order.total_price = total
        db.commit()
        db.refresh(new_order)
        return new_order

    except Exception:
        db.rollback()
        raise

@app.get("/orders/{id}", response_model=OrdersResponse)
def get_order_by_orders_id(id: int, db: Session = Depends(get_db)):
    existing_order = db.query(database_model.Orders).filter(database_model.Orders.id == id).first()
    if not existing_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return existing_order

@app.get("/users/{id}/orders", response_model=list[OrdersResponse])
def get_order_by_users_id(id: int, db: Session = Depends(get_db)):
    existing_user = db.query(database_model.Users).filter(database_model.Users.id == id).first()
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")
    return db.query(database_model.Orders).filter(database_model.Orders.user_id == id).all()

@app.put("/order/{order_id}/cancel", response_model=OrdersResponse)
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    try:
        existing_order = db.query(database_model.Orders).filter(database_model.Orders.id == order_id).first()
        if not existing_order:
            raise HTTPException(status_code=404, detail="Order not found")
        if existing_order.status == "delivered":
            raise HTTPException(status_code=400, detail="Order already delivered")
        if existing_order.status == "cancelled":
            raise HTTPException(status_code=400, detail="Order already cancelled")
        existing_order.status = "cancelled"    
        db.commit()
        db.refresh(existing_order)
        return existing_order
    except Exception:
        db.rollback()
        pass