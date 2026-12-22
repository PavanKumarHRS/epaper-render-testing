"""
Authentication helpers.

* Dashboard users   -> JWT bearer token issued by POST /api/auth/login
* ESP gateways      -> optional shared key in header  X-Gateway-Key   (env GATEWAY_API_KEY)
* Admin operations  -> header  X-Admin-Key                            (env ADMIN_API_KEY)

Environment (put in backend/.env):
    JWT_SECRET=<long random string>        REQUIRED in production
    JWT_EXPIRE_HOURS=12
    GATEWAY_API_KEY=<random>               optional; once set, every ESP request must send it
    ADMIN_API_KEY=<random>                 required for popup admin + creating users
    REQUIRE_GATEWAY_NAME=1                 optional; next-job then needs ?gateway_name=
"""
from __future__ import annotations

import hmac
import os
import secrets
import time
from collections import defaultdict, deque
from typing import Deque, Dict

import jwt
from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "12"))

_env_secret = os.getenv("JWT_SECRET", "").strip()
if _env_secret:
    JWT_SECRET = _env_secret
else:
    # Works, but every restart logs everybody out (and several workers would disagree).
    JWT_SECRET = secrets.token_urlsafe(48)
    print(
        "[security] WARNING: JWT_SECRET is not set - using a random secret for this process. "
        "Set JWT_SECRET in backend/.env.",
        flush=True,
    )

GATEWAY_API_KEY = os.getenv("GATEWAY_API_KEY", "").strip()
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "").strip()
REQUIRE_GATEWAY_NAME = os.getenv("REQUIRE_GATEWAY_NAME", "").strip().lower() in ("1", "true", "yes")

_bearer = HTTPBearer(auto_error=False)


# --------------------------------------------------------------------------
# Users (JWT)
# --------------------------------------------------------------------------

def create_access_token(user_id: int, username: str) -> str:
    now = int(time.time())
    payload = {
        "sub": str(user_id),  # PyJWT requires a string subject
        "username": username,
        "iat": now,
        "exp": now + JWT_EXPIRE_HOURS * 3600,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict:
    """Dependency: the logged-in user, taken ONLY from the signed token."""
    if creds is None or not creds.credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return {"id": int(payload["sub"]), "username": payload.get("username", "")}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expired, please log in again")
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")


# --------------------------------------------------------------------------
# Gateways and admin (shared keys)
# --------------------------------------------------------------------------

def require_gateway_key(x_gateway_key: str = Header(default="")) -> None:
    """ESP endpoints. If GATEWAY_API_KEY is unset the check is skipped (old firmware keeps working)."""
    if not GATEWAY_API_KEY:
        return
    if not hmac.compare_digest(x_gateway_key.encode(), GATEWAY_API_KEY.encode()):
        raise HTTPException(status_code=401, detail="Gateway key required")


def require_admin_key(x_admin_key: str = Header(default="")) -> None:
    """Admin operations. Fails CLOSED: with no ADMIN_API_KEY configured nothing is allowed."""
    if not ADMIN_API_KEY:
        raise HTTPException(status_code=503, detail="ADMIN_API_KEY is not configured on the server")
    if not hmac.compare_digest(x_admin_key.encode(), ADMIN_API_KEY.encode()):
        raise HTTPException(status_code=403, detail="Admin key required")


# --------------------------------------------------------------------------
# Login brute-force limiter (per process, in memory)
# --------------------------------------------------------------------------

_FAIL_WINDOW = 300  # seconds
_FAIL_LIMIT = 8
_fails: Dict[str, Deque[float]] = defaultdict(deque)


def login_blocked(key: str) -> bool:
    q = _fails[key]
    cutoff = time.time() - _FAIL_WINDOW
    while q and q[0] < cutoff:
        q.popleft()
    return len(q) >= _FAIL_LIMIT


def login_failed(key: str) -> None:
    _fails[key].append(time.time())


def login_ok(key: str) -> None:
    _fails.pop(key, None)
