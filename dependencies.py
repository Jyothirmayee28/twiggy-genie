# from fastapi import Depends, HTTPException
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# from auth import decode_access_token
# from database import SessionLocal
# from models import User

# from fastapi import Depends
# from dependencies import get_current_user

# security = HTTPBearer(auto_error=False)


# def get_current_user(
#     credentials: HTTPAuthorizationCredentials = Depends(security)
# ):
#     if credentials is None:
#         raise HTTPException(
#             status_code=401,
#             detail="Authentication required"
#         )

#     user_id = decode_access_token(credentials.credentials)

#     if user_id is None:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid or expired token"
#         )

#     with SessionLocal() as db:
#         user = db.get(User, user_id)

#         if user is None:
#             raise HTTPException(
#                 status_code=401,
#                 detail="User not found"
#             )

#         return user

# @app.get("/api/profile")
# def get_profile(user: User = Depends(get_current_user)):
#     return {
#         "id": user.id,
#         "name": user.name,
#         "email": user.email,
#         "city": user.city,
#         "address": user.address,
#         "diet": user.diet,
#         "allergens": user.allergens,
#         "budget": user.budget,
#         "lat": user.lat,
#         "lng": user.lng
#     }

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from auth import decode_access_token
from database import SessionLocal
from models import User

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    user_id = decode_access_token(credentials.credentials)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    with SessionLocal() as db:
        user = db.get(User, user_id)

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return user