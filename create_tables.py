from database import Base, engine
from models import (
    Restaurant, Dish, User, Cart,
    CartItem, OrderConfirmation, Order
)

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")