# from database import Base, engine
# from models import Restaurant, Dish

# Base.metadata.create_all(bind=engine)

# print("Database tables created successfully!")

from database import Base, engine
from models import Restaurant, Dish, User

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")