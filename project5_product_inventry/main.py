from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import database_model
from models import Product
from database_configuration import engine, session


app = FastAPI()

database_model.Base.metadata.create_all(engine)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def health():
    return "OK"

@app.get("/product", response_model=list[Product])
def get_all_product(db: Session = Depends(get_db)):
    return db.query(database_model.Product).all()

@app.post("/product", response_model=Product)
def add_product(product : Product, db : Session = Depends(get_db)):
    new_product = database_model.Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@app.put("/product/id/{id}", response_model=Product)
def update_product(id: int, product: Product, db: Session = Depends(get_db)):
    existing_product = db.query(database_model.Product).filter(database_model.Product.id == id).first()
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    existing_product.id = product.id
    existing_product.name = product.name
    existing_product.category = product.category
    existing_product.price = product.price
    existing_product.supplier = product.supplier
    existing_product.quantity = product.quantity
    db.commit()
    db.refresh(existing_product)
    return existing_product

@app.delete("/product/id/{id}", response_model=Product)
def delete_product_by_id(id: int, db: Session = Depends(get_db)):
    existing_product = db.query(database_model.Product).filter(database_model.Product.id == id).first()
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(existing_product)
    db.commit()
    return existing_product

@app.put("/product/id/{id}/stocks", response_model=Product)
def add_stock_to_existing_product(id:int, stock: int, db: Session = Depends(get_db)):
    existing_product = db.query(database_model.Product).filter(database_model.Product.id == id).first()
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    existing_product.quantity += stock
    db.commit()
    db.refresh(existing_product)
    return existing_product

@app.put("/product/id/{id}/sell", response_model=Product)
def product_sold(quantity_sold: int, id: int, db: Session = Depends(get_db)):
    product = db.query(database_model.Product).filter(database_model.Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if quantity_sold < 1:
        raise HTTPException(status_code=400, detail="Sold quantity cannot be less than 1")
    if quantity_sold > product.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    product.quantity -= quantity_sold
    db.commit()
    db.refresh(product)
    return product

@app.get("/product/low-stocks", response_model=list[Product])
def get_low_stocks(db: Session = Depends(get_db)):
    return db.query(database_model.Product).filter(database_model.Product.quantity < 5).all()

@app.get("/product/inventory-value")
def total_inventory_value(db: Session = Depends(get_db)):
    products = db.query(database_model.Product).all()
    total_value = 0
    for product in products:
        total_value += (product.price*product.quantity)
    return total_value


