from fastapi import FastAPI

app = FastAPI(title="Twiggy Genie")

@app.get("/")
def home():
    return {"message": "Welcome to Twiggy Genie!"}