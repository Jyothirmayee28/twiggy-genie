# from database import SessionLocal
# from models import Restaurant
# from dataset_loader import restaurants

from database import SessionLocal
from models import Restaurant, Dish
from dataset_loader import restaurants, dishes
from sqlalchemy.dialects.postgresql import insert

with SessionLocal() as db:
    for restaurant in restaurants:
        db.merge(Restaurant(**restaurant))

    db.commit()

    print("Total restaurants in database:", db.query(Restaurant).count())

with SessionLocal() as db:
    for i in range(0, len(dishes), 500):
        batch = dishes[i:i + 500]

        stmt = insert(Dish).values(batch)
        stmt = stmt.on_conflict_do_nothing(
            index_elements=["id"]
        )

        db.execute(stmt)

    db.commit()

    print("Total dishes in database:", db.query(Dish).count())