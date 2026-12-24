from pydantic import BaseModel, EmailStr, Field
from typing import Literal


class SignupRequest(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    city: Literal[
        "Bengaluru", "Mumbai", "Delhi",
        "Hyderabad", "Chennai", "Pune"
    ]
    address: str = Field(min_length=1)
    diet: Literal["veg", "nonveg", "jain", "eggetarian"]
    allergens: list[str] = Field(default_factory=list)
    budget: int = Field(default=500, gt=0)
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: Literal[
        "Bengaluru", "Mumbai", "Delhi",
        "Hyderabad", "Chennai", "Pune"
    ]
    budget: int = Field(default=500, gt=0)

class AddToCartRequest(BaseModel):
    dish_id: str = Field(min_length=1)
    quantity: int = Field(default=1, ge=1, le=100)

class UpdateCartRequest(BaseModel):
    dish_id: str = Field(min_length=1)
    quantity: int = Field(ge=0, le=100)

class PlaceOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=1)
    confirmed: bool = False
    extra_confirmed: bool = False