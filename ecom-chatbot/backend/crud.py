import json
from sqlalchemy.orm import Session
from . import models
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_user(db: Session, name: str, email: str, password: str):
    hashed_password = get_password_hash(password)
    user = models.User(name=name, email=email, hashed_password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_product(db: Session, name: str, description: str, price: float, category: str, image_url: str, stock_quantity: int):
    product = models.Product(name=name, description=description, price=price, category=category, image_url=image_url, stock_quantity=stock_quantity)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Product).offset(skip).limit(limit).all()

def get_product(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.product_id == product_id).first()

def get_product_by_name(db: Session, name: str):
    return db.query(models.Product).filter(models.Product.name == name).first()

def get_or_create_cart(db: Session, user_id: int):
    cart = db.query(models.Cart).filter(models.Cart.user_id == user_id).first()
    if not cart:
        cart = models.Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart

def add_to_cart(db: Session, user_id: int, product_id: int, quantity: int):
    cart = get_or_create_cart(db, user_id)
    cart_item = db.query(models.CartItem).filter(models.CartItem.cart_id == cart.cart_id, models.CartItem.product_id == product_id).first()
    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = models.CartItem(cart_id=cart.cart_id, product_id=product_id, quantity=quantity)
        db.add(cart_item)
    db.commit()
    db.refresh(cart_item)
    return cart_item

def get_cart_items(db: Session, user_id: int):
    cart = get_or_create_cart(db, user_id)
    return db.query(models.CartItem).filter(models.CartItem.cart_id == cart.cart_id).all()

def remove_from_cart(db: Session, user_id: int, product_id: int):
    cart = get_or_create_cart(db, user_id)
    cart_item = db.query(models.CartItem).filter(models.CartItem.cart_id == cart.cart_id, models.CartItem.product_id == product_id).first()
    if cart_item:
        db.delete(cart_item)
        db.commit()
    return cart_item

def create_order(db: Session, user_id: int, items: list, total_amount: float):
    import uuid
    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    order = models.Order(order_id=order_id, user_id=user_id, items=items, total_amount=total_amount, status="pending")
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

def get_order(db: Session, order_id: str):
    return db.query(models.Order).filter(models.Order.order_id == order_id).first()

def get_orders_by_user(db: Session, user_id: int):
    return db.query(models.Order).filter(models.Order.user_id == user_id).order_by(models.Order.created_at.desc()).all()

def create_payment(db: Session, order_id: str, amount: float, payment_method: str):
    payment = models.Payment(order_id=order_id, amount=amount, status="pending", payment_method=payment_method)
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment

def create_ticket(db: Session, user_id: int, issue_description: str):
    ticket = models.Ticket(user_id=user_id, issue_description=issue_description)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

def get_kb_docs(db: Session):
    return db.query(models.KBDocument).all()

def insert_kb_doc(db: Session, title: str, content: str, meta_data: dict, vector: list):
    doc = models.KBDocument(title=title, content=content, meta_data=meta_data, vector=json.dumps(vector))
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc

def get_kb_vectors(db: Session):
    docs = db.query(models.KBDocument).all()
    vectors, contents, ids = [], [], []
    for d in docs:
        if d.vector:
            vec = json.loads(d.vector)
            vectors.append(vec)
            contents.append(d.content)
            ids.append(d.doc_id)
    return ids, vectors, contents
