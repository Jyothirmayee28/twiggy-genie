import os
import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()


def hash_password(password: str):
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str):
    return password_hasher.verify(password, hashed_password)

load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]
ALGORITHM = "HS256"


def create_access_token(user_id: str):
    payload = {
        "sub": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=24)
    }

    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)

def decode_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]}
        )

        return payload["sub"]

    except jwt.InvalidTokenError:
        return None

if __name__ == "__main__":
    password = "TestPassword123"
    hashed = hash_password(password)

    print("Original password:", password)
    print("Hashed password:", hashed)
    print("Correct password:", verify_password(password, hashed))
    print("Wrong password:", verify_password("wrong123", hashed))

    token = create_access_token("user123")

    print("Decoded user ID:", decode_access_token(token))
    print("Invalid token:", decode_access_token("fake-token"))