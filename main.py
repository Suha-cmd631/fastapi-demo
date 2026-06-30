from fastapi import Depends,FastAPI
from database import session,engine
from models import Product
import db_models
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db_models.Base.metadata.create_all(bind=engine) // connect and create tables in the db connected
# @app.get("/")
# def greet():
#     return "Hello, World!"
products=[
    Product(id=1, name="Phone", description="A smartphone", price=699.99, quantity=50),
    Product(id=2, name="Laptop", description="A powerful laptop", price=999.99, quantity=30),
    Product(id=3, name="Pen", description="A blue ink pen", price=1.99, quantity=100),
    Product(id=4, name="Table", description="A wooden table", price=199.99, quantity=20), 
]

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db=session() 
    count=db.query(db_models.Product).count()
    if count==0:    
        for product in products:
            db.add(db_models.Product(**product.model_dump()))  #key-val pairs **, model dump gives in doc form
        db.commit()
init_db()

@app.get("/products")
def get_product(db: Session =Depends(get_db)):
    return db.query(db_models.Product).all()

@app.get("/products/{id}")
def get_product_by_id(id:int, db: Session =Depends(get_db)):
    product=db.query(db_models.Product).filter(db_models.Product.id==id).first()
    if product:
        return product
    return "product doesn't exist"

@app.post("/products")
def add_product(prod:Product, db: Session =Depends(get_db)):
    db.add(db_models.Product(**prod.model_dump()))
    db.commit()
    return {"message": "Product created successfully", "product": prod}

@app.put("/products/{id}")
def update_product(id:int, product:Product, db: Session =Depends(get_db)):
    db_product = db.query(db_models.Product).filter(db_models.Product.id == id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity
        db.commit()
        return "product updated"
    else:
        return "product doesn't exist"

@app.delete("/products/{id}")
def delete_product(id:int, db: Session =Depends(get_db)):
    db_product = db.query(db_models.Product).filter(db_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "product deleted"
    return "product doesn't exist"
