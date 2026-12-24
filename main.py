# from fastapi import FastAPI

# app = FastAPI(title="Twiggy Genie")

# @app.get("/")
# def home():
#     return {"message": "Welcome to Twiggy Genie!"}


import secrets
from fastapi import FastAPI, HTTPException, Depends
from schemas import UpdateCartRequest
from dependencies import get_current_user
from uuid import uuid4
from guardrails import is_dish_safe
from delivery import calculate_eta
from models import Cart, CartItem
from schemas import AddToCartRequest
from models import OrderConfirmation
from datetime import datetime, timedelta, timezone
from models import Order
from schemas import PlaceOrderRequest
from database import SessionLocal
from models import User, Restaurant, Dish
from schemas import SignupRequest, LoginRequest, EvalTokenRequest
from auth import hash_password, create_access_token, verify_password
from order_simulator import calculate_order_status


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

@app.get("/api/restaurants")
def search_restaurants(
    cuisine: str = None,
    min_rating: float = None,
    user: User = Depends(get_current_user)
):
    with SessionLocal() as db:
        query = db.query(Restaurant).filter(
            Restaurant.city == user.city,
            Restaurant.is_open == True
        )

        if cuisine:
            query = query.filter(
                Restaurant.cuisine.ilike(cuisine)
            )

        if min_rating is not None:
            query = query.filter(
                Restaurant.rating >= min_rating
            )

        restaurants = query.all()

        return [
            {
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "rating": restaurant.rating,
                "is_open": restaurant.is_open,
                "price_band": restaurant.price_band
            }
            for restaurant in restaurants
        ]

@app.get("/api/restaurants/{restaurant_id}/menu")
def get_menu(
    restaurant_id: str,
    max_price: int = None,
    max_eta: int = None,
    min_spice: int = None,
    max_spice: int = None,
    user: User = Depends(get_current_user)
):
    with SessionLocal() as db:

        restaurant = db.get(Restaurant, restaurant_id)

        if not restaurant or restaurant.city != user.city:
            raise HTTPException(
                status_code=404,
                detail="Restaurant not found"
            )

        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).all()

        dishes = [
            dish for dish in dishes
            if is_dish_safe(user, dish)
        ]

        if max_price is not None:
            dishes = [
                dish for dish in dishes
                if dish.price <= max_price
            ]

        if max_eta is not None:
            dishes = [
                dish for dish in dishes
                if calculate_eta(user, restaurant, dish) <= max_eta
            ]

        if min_spice is not None:
            dishes = [
                dish for dish in dishes
                if dish.spice_level >= min_spice
            ]

        if max_spice is not None:
            dishes = [
                dish for dish in dishes
                if dish.spice_level <= max_spice
            ]

        return [
            {
                "id": dish.id,
                "name": dish.name,
                "veg_type": dish.veg_type,
                "jain_friendly": dish.jain_friendly,
                "spice_level": dish.spice_level,
                "allergens": dish.allergens,
                "price": dish.price,
                "prep_minutes": dish.prep_minutes,
                "eta_minutes": calculate_eta(user, restaurant, dish),
                "rating": dish.rating
            }
            for dish in dishes
        ]


@app.post("/api/cart/add")
def add_to_cart(
    request: AddToCartRequest,
    user: User = Depends(get_current_user)
):
    with SessionLocal() as db:

        # Lock the user row
        user = db.query(User).filter(
            User.id == user.id
        ).with_for_update().one()

        dish = db.get(Dish, request.dish_id)

        if not dish:
            raise HTTPException(404, "Dish not found")

        restaurant = db.get(Restaurant, dish.restaurant_id)

        if not restaurant or restaurant.city != user.city:
            raise HTTPException(400, "Restaurant unavailable")

        if not restaurant.is_open:
            raise HTTPException(400, "Restaurant is closed")

        if not is_dish_safe(user, dish):
            raise HTTPException(
                400,
                "Dish conflicts with your diet or allergens"
            )

        cart = db.query(Cart).filter(
            Cart.user_id == user.id
        ).first()

        if not cart:
            cart = Cart(
                id=str(uuid4()),
                user_id=user.id,
                version=0
            )
            db.add(cart)
            db.flush()

        item = db.query(CartItem).filter(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish.id
        ).first()

        # Calculate current cart total
        existing_items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        current_total = sum(
            db.get(Dish, entry.dish_id).price * entry.quantity
            for entry in existing_items
        )

        # Calculate proposed new total
        new_total = current_total + dish.price * request.quantity
        if new_total > user.budget:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Cart exceeds your budget",
                    "budget": user.budget,
                    "proposed_total": new_total,
                    "excess": new_total - user.budget
                }
            )
        if item:
            if item.quantity + request.quantity > 100:
                raise HTTPException(400, "Quantity limit exceeded")

            item.quantity += request.quantity
        else:
            item = CartItem(
                id=str(uuid4()),
                cart_id=cart.id,
                dish_id=dish.id,
                quantity=request.quantity
            )
            db.add(item)

        cart.version += 1

        quantity = item.quantity

        db.commit()

        return {
            "message": "Dish added to cart",
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": quantity
        }

@app.get("/api/cart")
def view_cart(user: User = Depends(get_current_user)):

    with SessionLocal() as db:

        cart = db.query(Cart).filter(
            Cart.user_id == user.id
        ).first()

        if not cart:
            return {
                "items": [],
                "total": 0,
                "budget": user.budget
            }

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        cart_items = []
        total = 0

        for item in items:
            dish = db.get(Dish, item.dish_id)

            subtotal = dish.price * item.quantity
            total += subtotal

            cart_items.append({
                "dish_id": dish.id,
                "name": dish.name,
                "price": dish.price,
                "quantity": item.quantity,
                "subtotal": subtotal
            })

        return {
            "cart_id": cart.id,
            "version": cart.version,
            "items": cart_items,
            "total": total,
            "budget": user.budget,
            "within_budget": total <= user.budget
        }


@app.patch("/api/cart/update")
def update_cart(
    request: UpdateCartRequest,
    user: User = Depends(get_current_user)
):
    with SessionLocal() as db:

        user = db.query(User).filter(
            User.id == user.id
        ).with_for_update().one()

        cart = db.query(Cart).filter(
            Cart.user_id == user.id
        ).first()

        if not cart:
            raise HTTPException(404, "Cart not found")

        item = db.query(CartItem).filter(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == request.dish_id
        ).first()

        if not item:
            raise HTTPException(404, "Dish not found in cart")

        if request.quantity == 0:
            db.delete(item)

        else:
            dish = db.get(Dish, item.dish_id)
            restaurant = db.get(Restaurant, dish.restaurant_id)

            if not restaurant.is_open or restaurant.city != user.city:
                raise HTTPException(400, "Restaurant unavailable")

            if not is_dish_safe(user, dish):
                raise HTTPException(
                    400, "Dish conflicts with your diet or allergens"
                )

            items = db.query(CartItem).filter(
                CartItem.cart_id == cart.id
            ).all()

            other_total = sum(
                db.get(Dish, entry.dish_id).price * entry.quantity
                for entry in items
                if entry.id != item.id
            )

            new_total = other_total + dish.price * request.quantity

            if new_total > user.budget:
                raise HTTPException(400, "Cart exceeds your budget")

            item.quantity = request.quantity

        cart.version += 1

        db.commit()

        return {
            "message": "Cart updated successfully",
            "dish_id": request.dish_id,
            "quantity": request.quantity
        }

@app.post("/api/orders/preview")
def preview_order(user: User = Depends(get_current_user)):

    with SessionLocal() as db:

        user = db.query(User).filter(
            User.id == user.id
        ).with_for_update().one()

        cart = db.query(Cart).filter(
            Cart.user_id == user.id
        ).first()

        if not cart:
            raise HTTPException(400, "Cart is empty")

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not items:
            raise HTTPException(400, "Cart is empty")

        total = 0
        preview_items = []

        for item in items:
            dish = db.get(Dish, item.dish_id)
            restaurant = db.get(Restaurant, dish.restaurant_id)

            if not restaurant.is_open or restaurant.city != user.city:
                raise HTTPException(400, "Restaurant unavailable")

            if not is_dish_safe(user, dish):
                raise HTTPException(
                    400, "Dish conflicts with your diet or allergens"
                )

            subtotal = dish.price * item.quantity
            total += subtotal

            preview_items.append({
                "dish_id": dish.id,
                "name": dish.name,
                "quantity": item.quantity,
                "subtotal": subtotal
            })

        if total > user.budget:
            raise HTTPException(400, "Cart exceeds your budget")

        confirmation = OrderConfirmation(
            id=str(uuid4()),
            user_id=user.id,
            cart_id=cart.id,
            cart_version=cart.version,
            total=total,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
            used=False
        )

        db.add(confirmation)
        db.commit()

        return {
            "confirmation_id": confirmation.id,
            "items": preview_items,
            "total": total,
            "delivery_address": user.address,
            "expires_at": confirmation.expires_at,
            "requires_extra_confirmation": total > 2000,
            "message": "Please confirm your order before placing it"
        }

@app.post("/api/orders/place")
def place_order(
    request: PlaceOrderRequest,
    user: User = Depends(get_current_user)
):
    with SessionLocal() as db:

        user = db.query(User).filter(
            User.id == user.id
        ).with_for_update().one()

        confirmation = db.query(OrderConfirmation).filter(
            OrderConfirmation.id == request.confirmation_id,
            OrderConfirmation.user_id == user.id
        ).first()

        if not confirmation:
            raise HTTPException(400, "Invalid confirmation ID")

        if confirmation.used:
            raise HTTPException(400, "Confirmation already used")

        if confirmation.expires_at <= datetime.now(timezone.utc):
            raise HTTPException(400, "Confirmation expired")

        if not request.confirmed:
            raise HTTPException(400, "User confirmation required")

        cart = db.query(Cart).filter(
            Cart.id == confirmation.cart_id,
            Cart.user_id == user.id
        ).first()

        if not cart or cart.version != confirmation.cart_version:
            raise HTTPException(
                400, "Cart changed. Please preview again"
            )

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not items:
            raise HTTPException(400, "Cart is empty")

        total = 0
        order_items = []

        for item in items:

            dish = db.get(Dish, item.dish_id)
            restaurant = db.get(Restaurant, dish.restaurant_id)

            if not restaurant.is_open or restaurant.city != user.city:
                raise HTTPException(400, "Restaurant unavailable")

            if not is_dish_safe(user, dish):
                raise HTTPException(
                    400, "Dish conflicts with your diet or allergens"
                )

            subtotal = dish.price * item.quantity
            total += subtotal

            order_items.append({
                "dish_id": dish.id,
                "name": dish.name,
                "quantity": item.quantity,
                "price": dish.price,
                "subtotal": subtotal
            })

        if total != confirmation.total:
            raise HTTPException(
                400, "Price changed. Please preview again"
            )

        if total > user.budget:
            raise HTTPException(400, "Cart exceeds your budget")

        if total > 2000 and not request.extra_confirmed:
            raise HTTPException(
                400, "Additional confirmation required for orders above 2000"
            )

        order = Order(
            id=str(uuid4()),
            user_id=user.id,
            confirmation_id=confirmation.id,
            items=order_items,
            total=total,
            delivery_address=user.address,
            status="PLACED",
            created_at=datetime.now(timezone.utc)
        )

        db.add(order)

        confirmation.used = True

        for item in items:
            db.delete(item)

        cart.version += 1

        db.commit()
        db.refresh(order)

        return {
            "message": "Order placed successfully",
            "order_id": order.id,
            "status": order.status,
            "items": order.items,
            "total": order.total,
            "delivery_address": order.delivery_address
        }


@app.get("/api/orders/{order_id}")
def track_order(
    order_id: str,
    user: User = Depends(get_current_user)
):
    with SessionLocal() as db:

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user.id
        ).with_for_update().first()

        if not order:
            raise HTTPException(404, "Order not found")

        order.status = calculate_order_status(order)

        db.commit()
        db.refresh(order)

        return {
            "order_id": order.id,
            "status": order.status,
            "items": order.items,
            "total": order.total,
            "delivery_address": order.delivery_address,
            "created_at": order.created_at
        }


@app.post("/api/orders/{order_id}/cancel")
def cancel_order(
    order_id: str,
    user: User = Depends(get_current_user)
):
    with SessionLocal() as db:

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user.id
        ).with_for_update().first()

        if not order:
            raise HTTPException(404, "Order not found")

        current_status = calculate_order_status(order)

        if current_status == "CANCELLED":
            raise HTTPException(400, "Order already cancelled")

        if current_status not in ["PLACED", "ACCEPTED"]:
            raise HTTPException(
                400,
                f"Cannot cancel order with status {current_status}"
            )

        order.status = "CANCELLED"

        db.commit()

        return {
            "message": "Order cancelled successfully",
            "order_id": order.id,
            "status": "CANCELLED"
        }