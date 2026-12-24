from sqlalchemy import Column, String, Float, Integer, Boolean, Text
from database import Base
from sqlalchemy import ForeignKey, JSON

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