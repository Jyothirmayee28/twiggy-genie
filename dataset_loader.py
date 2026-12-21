import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data" / "twiggy_genie_v1"

with open(DATA_DIR / "restaurants.json", encoding="utf-8") as file:
    restaurants = json.load(file)

print("Total restaurants:", len(restaurants))
print("First restaurant:", restaurants[0])

with open(DATA_DIR / "dishes.json", encoding="utf-8") as file:
    dishes = json.load(file)

print("Total dishes:", len(dishes))
print("First dish:", dishes[0])

with open(DATA_DIR / "intents.json", encoding="utf-8") as file:
    intents = json.load(file)

print("Total intents:", len(intents))
print("First intent:", intents[0])