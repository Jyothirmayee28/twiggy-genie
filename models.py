from sqlalchemy import Column, String, Float, Integer, Boolean, Text
from database import Base
from sqlalchemy import ForeignKey, JSON
from sqlalchemy import DateTime

class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=False)
    cuisine = Column(String, nullable=False)
    description = Column(Text)
    lat = Column(Float)
    lng = Column(Float)
    rating = Column(Float)
    open_hours = Column(String)
    is_open = Column(Boolean, nullable=False)
    price_band = Column(Integer)

class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String, primary_key=True)
    restaurant_id = Column(
        String, ForeignKey("restaurants.id"), nullable=False
    )
    name = Column(String, nullable=False)
    veg_type = Column(String, nullable=False)
    jain_friendly = Column(Boolean, nullable=False)
    spice_level = Column(Integer)
    allergens = Column(JSON, nullable=False)
    price = Column(Integer, nullable=False)
    prep_minutes = Column(Integer)
    rating = Column(Float)

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    city = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    diet = Column(String, nullable=False)
    allergens = Column(JSON, nullable=False, default=list)
    budget = Column(Integer, nullable=False, default=500)
    lat = Column(Float)
    lng = Column(Float)


class Cart(Base):
    __tablename__ = "carts"

    id = Column(String, primary_key=True)

    user_id = Column(
        String,
        ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    version = Column(Integer, nullable=False, default=0)


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(String, primary_key=True)

    cart_id = Column(
        String,
        ForeignKey("carts.id"),
        nullable=False
    )

    dish_id = Column(
        String,
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = Column(Integer, nullable=False, default=1)

class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id = Column(String, primary_key=True)

    user_id = Column(
        String,
        ForeignKey("users.id"),
        nullable=False
    )

    cart_id = Column(
        String,
        ForeignKey("carts.id"),
        nullable=False
    )

    cart_version = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    used = Column(Boolean, nullable=False, default=False)


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True)

    user_id = Column(
        String,
        ForeignKey("users.id"),
        nullable=False
    )

    confirmation_id = Column(
        String,
        ForeignKey("order_confirmations.id"),
        nullable=False,
        unique=True
    )

    items = Column(JSON, nullable=False)
    total = Column(Integer, nullable=False)
    delivery_address = Column(Text, nullable=False)

    status = Column(
        String,
        nullable=False,
        default="PLACED"
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False
    )