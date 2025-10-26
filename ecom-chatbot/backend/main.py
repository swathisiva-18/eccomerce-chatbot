from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from .database import Base, engine, get_db
from . import models, crud
from .schemas import ChatRequest, IngestRequest, UserCreate, UserLogin, Token, ProductCreate, ProductResponse, CartItemRequest, CartItemResponse, OrderCreate, OrderResponse, PaymentResponse, TicketRequest
from .rag import retrieve_similar_docs, assemble_prompt
from .oolama_client import call_oolama_generate
from .ingest import ingest_document
from jose import JWTError, jwt
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="E-commerce Application with RAG Chatbot")

app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
async def root():
    return FileResponse("frontend/index.html")

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = crud.get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
    return user

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/register", response_model=Token)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    crud.create_user(db=db, name=user.name, email=user.email, password=user.password)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.email}, expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/products", response_model=ProductResponse)
async def create_product(product: ProductCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.create_product(db=db, name=product.name, description=product.description, price=product.price, category=product.category, image_url=product.image_url, stock_quantity=product.stock_quantity)

@app.get("/products", response_model=List[ProductResponse])
async def get_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    products = crud.get_products(db, skip=skip, limit=limit)
    return products

@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    product = crud.get_product(db, product_id=product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.post("/cart/add", response_model=CartItemResponse)
async def add_to_cart(item: CartItemRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.add_to_cart(db=db, user_id=current_user.user_id, product_id=item.product_id, quantity=item.quantity)

@app.get("/cart", response_model=List[CartItemResponse])
async def get_cart(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.get_cart_items(db=db, user_id=current_user.user_id)

@app.delete("/cart/remove/{product_id}")
async def remove_from_cart(product_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    crud.remove_from_cart(db=db, user_id=current_user.user_id, product_id=product_id)
    return {"message": "Item removed from cart"}

@app.post("/checkout", response_model=OrderResponse)
async def checkout(order: OrderCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    total_amount = sum(item['price'] * item['quantity'] for item in order.items)
    order_db = crud.create_order(db=db, user_id=current_user.user_id, items=order.items, total_amount=total_amount)
    crud.create_payment(db=db, order_id=order_db.order_id, amount=total_amount, payment_method=order.payment_method)
    return {"order_id": order_db.order_id, "status": order_db.status, "total_amount": order_db.total_amount, "items": order_db.items}

@app.get("/orders", response_model=List[OrderResponse])
async def get_orders(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    orders = crud.get_orders_by_user(db, user_id=current_user.user_id)
    return [{"order_id": o.order_id, "status": o.status, "total_amount": o.total_amount, "items": o.items} for o in orders]

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    order = crud.get_order(db, order_id=order_id)
    if order is None or order.user_id != current_user.user_id:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"order_id": order.order_id, "status": order.status, "total_amount": order.total_amount, "items": order.items}

@app.post("/ingest")
async def ingest(request: IngestRequest, db: Session = Depends(get_db)):
    ingest_document(request.title, request.content, request.meta_data)
    return {"message": f"Document '{request.title}' ingested."}

@app.post("/chat")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    message = request.message
    order_id = request.order_id
    order = crud.get_order(db, order_id) if order_id else None
    order_info = order.__dict__ if order else None
    docs = retrieve_similar_docs(db, message, top_k=3)
    prompt = assemble_prompt(message, docs, order_info)
    reply = call_oolama_generate(prompt)
    return {"response": reply, "docs_used": len(docs)}

@app.post("/ticket")
async def create_ticket(ticket: TicketRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    ticket_db = crud.create_ticket(db, user_id=current_user.user_id, issue_description=ticket.issue_description)
    return {"ticket_id": ticket_db.ticket_id}

@app.post("/seed")
async def seed_data(db: Session = Depends(get_db)):
    # Create sample products
    sample_products = [
        {"name": "Laptop", "description": "High-performance laptop for work and gaming.", "price": 999.99, "category": "Electronics", "image_url": "https://example.com/laptop.jpg", "stock_quantity": 10},
        {"name": "Smartphone", "description": "Latest smartphone with advanced camera.", "price": 699.99, "category": "Electronics", "image_url": "https://example.com/phone.jpg", "stock_quantity": 20},
        {"name": "T-Shirt", "description": "Comfortable cotton t-shirt.", "price": 19.99, "category": "Clothing", "image_url": "https://example.com/tshirt.jpg", "stock_quantity": 50},
        {"name": "Jeans", "description": "Slim fit jeans for casual wear.", "price": 49.99, "category": "Clothing", "image_url": "https://example.com/jeans.jpg", "stock_quantity": 30},
        {"name": "Book", "description": "Bestselling novel.", "price": 14.99, "category": "Books", "image_url": "https://example.com/book.jpg", "stock_quantity": 100},
    ]
    for prod in sample_products:
        if not crud.get_product_by_name(db, prod["name"]):  # Avoid duplicates
            crud.create_product(db=db, **prod)
    
    # Ingest sample docs for RAG (product descriptions)
    sample_docs = [
        {"title": "Laptop Info", "content": "This laptop features Intel i7, 16GB RAM, 512GB SSD, suitable for programming and gaming.", "meta_data": {"category": "Electronics"}},
        {"title": "Smartphone Info", "content": "Android smartphone with 128GB storage, triple camera, long battery life.", "meta_data": {"category": "Electronics"}},
        {"title": "T-Shirt Info", "content": "Available in sizes S-XXL, machine washable, breathable fabric.", "meta_data": {"category": "Clothing"}},
        {"title": "Jeans Info", "content": "Denim jeans, stretch fabric, available in blue and black.", "meta_data": {"category": "Clothing"}},
        {"title": "Book Info", "content": "Fiction novel about adventure, 300 pages, paperback.", "meta_data": {"category": "Books"}},
    ]
    from .ingest import ingest_document
    for doc in sample_docs:
        ingest_document(doc["title"], doc["content"], doc["meta_data"])
    
    return {"message": "Sample data seeded: 5 products and 5 docs for RAG."}
