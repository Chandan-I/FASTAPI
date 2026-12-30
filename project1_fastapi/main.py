from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from models import Product
from database_config import session, engine 
import database_model

app = FastAPI()
database_model.Base.metadata.create_all(bind=engine)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def greet():
    return "Hello Developer"

@app.get("/products", response_model=list[Product])
def get_all_products(db: Session = Depends(get_db)):
    return db.query(database_model.Product).all()
    
@app.get("/product/{id}", response_model=Product)
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    product = db.query(database_model.Product).filter(database_model.Product.id == id).first()
    # We use '.first()' so that if record matches then we get the record else we get None
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
@app.post("/product", response_model=Product)
def add_product(product : Product, db: Session = Depends(get_db)):
    new_product = database_model.Product(**product.model_dump())
    # We write **product.model_dump() → ** unpacks all the key-value pairs from the dictionary 
    # as individual keyword arguments and passes them to the SQLAlchemy Product model constructor.
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@app.put("/product", response_model=Product)
def update_product(id: int, product: Product, db:Session = Depends(get_db)):
    existing_product = db.query(database_model.Product).filter(database_model.Product.id == id).first()
    # We use '.first()' so that if record matches then we get the record else we get None
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    existing_product.name = product.name
    existing_product.description = product.description
    existing_product.price = product.price
    existing_product.quantity = product.quantity

    db.commit()
    db.refresh(existing_product)
    
    return existing_product

@app.delete("/product", response_model=Product)
def delete_product_by_id(id: int, db: Session = Depends(get_db)):
    product = db.query(database_model.Product).filter(database_model.Product.id == id).first()
    # We use '.first()' so that if record matches then we get the record else we get None
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return product
