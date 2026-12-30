from fastapi import FastAPI, Depends, HTTPException
from models import CreateProducts, CreateStockIn, CreateStockOut, CreateSuppliers
from models import ResponseProducts, ResponseStockRecords, ResponseSuppliers
from database_configuration import session, engine
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import database_models

database_models.Base.metadata.create_all(bind = engine)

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

@app.post("/products", response_model=ResponseProducts)
def add_product(product: CreateProducts, db : Session = Depends(get_db)):
    new_product = database_models.Products(**product.model_dump())
    if product.price <= 0:
        raise HTTPException(status_code=400, detail="Product price must be greater than 0")
    if product.stock_quantity < 0:
        raise HTTPException(status_code=400, detail="Product stock must be greater than 0")
    try:
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        return new_product
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.get("/products", response_model=list[ResponseProducts])
def get_products(db: Session = Depends(get_db)):
    return db.query(database_models.Products).all()

@app.get("/products/low-stock", response_model=list[ResponseProducts])
def get_low_stock_products(minimum_stock: int, db: Session=Depends(get_db)):
    return db.query(database_models.Products).filter(database_models.Products.stock_quantity <= minimum_stock).all()


@app.get("/products/{product_id}", response_model=ResponseProducts)
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Products).filter(database_models.Products.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.put("/products/{product_id}", response_model=ResponseProducts)
def update_product(product: CreateProducts, product_id: int, db: Session=Depends(get_db)):
    existing_product = db.query(database_models.Products).filter(database_models.Products.id == product_id).first()
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.price <= 0:
        raise HTTPException(status_code=400, detail="Price must be greater than 0")
    if product.stock_quantity < 0:
        raise HTTPException(status_code=400, detail="Stock cannot be negative")
    existing_product.name = product.name
    existing_product.description = product.description
    existing_product.price = product.price
    existing_product.stock_quantity = product.stock_quantity
    try:
        db.commit()
        db.refresh(existing_product)
        return existing_product
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session=Depends(get_db)):
    product = db.query(database_models.Products).filter(database_models.Products.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    # check if product has stock history
    if db.query(database_models.StockRecords).filter(database_models.StockRecords.product_id == product_id).first():
        raise HTTPException(status_code=400, detail="Cannot delete product with product history")
    try:
        db.delete(product)
        db.commit()
        return "Successfully deleted product"
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.post("/suppliers", response_model=ResponseSuppliers)
def add_supplier(supplier: CreateSuppliers, db: Session=Depends(get_db)):
    new_supplier = database_models.Suppliers(**supplier.model_dump())
    if db.query(database_models.Suppliers).filter(database_models.Suppliers.email == new_supplier.email).first():
        raise HTTPException(status_code=409, detail="Supplier already exists")
    try:
        db.add(new_supplier)
        db.commit()
        db.refresh(new_supplier)
        return new_supplier
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.get("/suppliers", response_model=list[ResponseSuppliers])
def get_suppliers(db: Session=Depends(get_db)):
    return db.query(database_models.Suppliers).all()

@app.get("/suppliers/{supplier_id}", response_model=ResponseSuppliers)
def get_supplier_by_id(supplier_id: int, db: Session=Depends(get_db)):
    supplier = db.query(database_models.Suppliers).filter(database_models.Suppliers.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier

@app.post("/stock/in", response_model=ResponseStockRecords)
def add_stock(stock: CreateStockIn, db: Session=Depends(get_db)):
    new_stock = database_models.StockRecords(**stock.model_dump())
    product_id = new_stock.product_id
    supplier_id = new_stock.supplier_id
    # check product
    product = db.query(database_models.Products).filter(database_models.Products.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not available")
    # check supplier
    supplier = db.query(database_models.Suppliers).filter(database_models.Suppliers.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not available")
    if new_stock.quantity <= 0:
        raise HTTPException(status_code=400, detail="Product stock must be greater than 0")
    product.stock_quantity += new_stock.quantity
    new_stock.created_at = datetime.now(timezone.utc)
    new_stock.type = "stock-in"
    try:
        db.add(new_stock)
        db.commit()
        db.refresh(new_stock)
        return new_stock
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.post(("/stock/out"), response_model=ResponseStockRecords)
def sell_product(stock: CreateStockOut, db: Session=Depends(get_db)):
    new_stock = database_models.StockRecords(**stock.model_dump())
    product_id = new_stock.product_id
    # check product
    product = db.query(database_models.Products).filter(database_models.Products.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not available")
    if product.stock_quantity < new_stock.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock to sell")
    if new_stock.quantity <= 0:
        raise HTTPException(status_code=400, detail="Selling quantity must be positive")
    product.stock_quantity -= new_stock.quantity
    new_stock.created_at = datetime.now(timezone.utc)
    new_stock.type = "stock-out"
    try:
        db.add(new_stock)
        db.commit()
        db.refresh(new_stock)
        return new_stock
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")

@app.get("/stock", response_model=list[ResponseStockRecords])
def get_all_stocks(db: Session=Depends(get_db)):
    return db.query(database_models.StockRecords).all()

@app.get("/products/{product_id}/stock-history", response_model=list[ResponseStockRecords])
def get_product_stock_history(product_id: int, db: Session=Depends(get_db)):
    # check product
    product = db.query(database_models.Products).filter(database_models.Products.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not available")
    # check stock
    stock = db.query(database_models.StockRecords).filter(database_models.StockRecords.product_id == product_id).all()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    return stock

@app.get("/products/{product_id}/stock")
def get_product_stock(product_id: int, db: Session=Depends(get_db)):
    # check product
    product = db.query(database_models.Products).filter(database_models.Products.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not available")
    return product.stock_quantity