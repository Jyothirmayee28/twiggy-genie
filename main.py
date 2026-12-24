# from fastapi import FastAPI

# app = FastAPI(title="Twiggy Genie")

# @app.get("/")
# def home():
#     return {"message": "Welcome to Twiggy Genie!"}


import secrets
from fastapi import FastAPI, HTTPException, Depends
from dependencies import get_current_user
from uuid import uuid4

from database import SessionLocal
from models import User
from schemas import SignupRequest, LoginRequest, EvalTokenRequest
from auth import hash_password, create_access_token, verify_password

app = FastAPI(title="Twiggy Genie")


@app.get("/")
def home():
    return {"message": "Welcome to Twiggy Genie!"}


@app.post("/api/auth/signup", status_code=201)
def signup(request: SignupRequest):

    with SessionLocal() as db:

        existing_user = db.query(User).filter(
            User.email == request.email.lower()
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        user = User(
            id=str(uuid4()),
            name=request.name,
            email=request.email.lower(),
            password_hash=hash_password(request.password),
            city=request.city,
            address=request.address,
            diet=request.diet,
            allergens=request.allergens,
            budget=request.budget,
            lat=request.lat,
            lng=request.lng
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return {
            "message": "Signup successful",
            "user_id": user.id,
            "token": create_access_token(user.id)
        }

@app.post("/api/auth/login")
def login(request: LoginRequest):

    with SessionLocal() as db:

        user = db.query(User).filter(
            User.email == request.email.lower()
        ).first()

        if not user or not verify_password(
            request.password, user.password_hash
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        return {
            "message": "Login successful",
            "user_id": user.id,
            "token": create_access_token(user.id)
        }

@app.get("/api/profile")
def get_profile(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "city": user.city,
        "address": user.address,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": user.budget,
        "lat": user.lat,
        "lng": user.lng
    }

CITY_COORDINATES = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567)
}


@app.post("/api/eval/token")
def create_eval_token(request: EvalTokenRequest):

    user_id = str(uuid4())
    lat, lng = CITY_COORDINATES[request.city]

    with SessionLocal() as db:

        user = User(
            id=user_id,
            name="Evaluation User",
            email=f"eval_{user_id}@example.com",
            password_hash=hash_password(secrets.token_hex(32)),
            city=request.city,
            address=f"Evaluation address, {request.city}",
            diet=request.diet,
            allergens=request.allergens,
            budget=request.budget,
            lat=lat,
            lng=lng
        )

        db.add(user)
        db.commit()

    return {
        "token": create_access_token(user_id)
    }