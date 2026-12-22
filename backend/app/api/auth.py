import os

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from passlib.context import CryptContext

from app.security import (
    create_access_token,
    get_current_user,
    login_blocked,
    login_failed,
    login_ok,
    require_admin_key,
)
from app.services.database import get_connection

router = APIRouter(prefix="/api/auth", tags=["Auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Registration is closed by default. Customers are created by you (admin key),
# or set ALLOW_PUBLIC_REGISTER=1 to open it again.
ALLOW_PUBLIC_REGISTER = os.getenv("ALLOW_PUBLIC_REGISTER", "").strip().lower() in ("1", "true", "yes")
MIN_PASSWORD_LENGTH = 8


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def _register_guard(request: Request) -> None:
    if ALLOW_PUBLIC_REGISTER:
        return
    require_admin_key(request.headers.get("x-admin-key", ""))


@router.post("/register")
def register(req: RegisterRequest, request: Request):
    _register_guard(request)

    username = (req.username or "").strip()
    password = req.password or ""
    if not username or not password:
        raise HTTPException(status_code=400, detail="username and password required")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise HTTPException(
            status_code=400, detail=f"password must be at least {MIN_PASSWORD_LENGTH} characters"
        )

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id FROM users WHERE username=%s", (username,))
        if cur.fetchone():
            raise HTTPException(status_code=400, detail="username already exists")

        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, hash_password(password)),
        )
        conn.commit()
        return {"success": True, "message": "User created"}
    finally:
        cur.close()
        conn.close()


@router.post("/login")
def login(req: LoginRequest, request: Request):
    username = (req.username or "").strip()
    password = req.password or ""
    if not username or not password:
        raise HTTPException(status_code=400, detail="username and password required")

    # too many wrong passwords from this address for this username -> wait
    client_ip = request.client.host if request.client else "?"
    limiter_key = f"{client_ip}|{username.lower()}"
    if login_blocked(limiter_key):
        raise HTTPException(status_code=429, detail="Too many failed attempts. Try again in a few minutes.")

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT id, username, password_hash FROM users WHERE username=%s",
            (username,),
        )
        user = cur.fetchone()
        if not user or not verify_password(password, user["password_hash"]):
            login_failed(limiter_key)
            raise HTTPException(status_code=401, detail="Invalid username or password")

        login_ok(limiter_key)
        # The dashboard stores this "user" object as-is, so the token travels inside it.
        return {
            "success": True,
            "message": "Login success",
            "user": {
                "id": user["id"],
                "username": user["username"],
                "token": create_access_token(user["id"], user["username"]),
            },
        }
    finally:
        cur.close()
        conn.close()


@router.get("/me")
def me(current: dict = Depends(get_current_user)):
    """Is my token still valid? Returns who the server thinks I am."""
    return {"success": True, "user": current}
