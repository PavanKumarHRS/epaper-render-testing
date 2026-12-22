"""
Tag / token numbering per user.

users.tag_prefix  e.g. 'AB'     (assigned by admin)
users.tag_count   e.g. 100      (assigned by admin)

A user may only have tokens AB1 ... AB100. The dashboard cannot create anything else.
A user with no tag_prefix keeps the old free-form behaviour.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

from fastapi import APIRouter, Depends, HTTPException

from app.security import get_current_user
from app.services.database import get_connection

router = APIRouter(prefix="/api/tags", tags=["Tags"])

MAX_TAGS = 10000  # safety cap for a single user


def ensure_tag_columns() -> None:
    conn = get_connection()
    try:
        cur = conn.cursor()
        for col, ddl in (
            ("tag_prefix", "ALTER TABLE users ADD COLUMN tag_prefix VARCHAR(10) NULL"),
            ("tag_count", "ALTER TABLE users ADD COLUMN tag_count INT NOT NULL DEFAULT 0"),
        ):
            cur.execute("SHOW COLUMNS FROM users LIKE %s", (col,))
            if cur.fetchone() is None:
                cur.execute(ddl)
        conn.commit()
        cur.close()
    finally:
        conn.close()


def get_tag_config(user_id: int) -> Tuple[Optional[str], int]:
    """(prefix, count) for the user; prefix is None if none is assigned."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT tag_prefix, tag_count FROM users WHERE id=%s", (int(user_id),))
        row = cur.fetchone()
        cur.close()
        if not row:
            return None, 0
        prefix = (row[0] or "").strip().upper() or None
        count = max(0, min(int(row[1] or 0), MAX_TAGS))
        return prefix, count
    finally:
        conn.close()


def token_allowed(user_id: Optional[int], display_id: Optional[str]) -> Optional[str]:
    """None if the token is allowed for this user, otherwise an error message."""
    if user_id is None:
        return None  # no user context (dev / old callers): no enforcement
    prefix, count = get_tag_config(user_id)
    if not prefix:
        return None  # no tags assigned: old free-form behaviour
    token = (display_id or "").strip().upper()
    m = re.fullmatch(re.escape(prefix) + r"(\d+)", token)
    if not m or token != f"{prefix}{int(m.group(1))}" or not (1 <= int(m.group(1)) <= count):
        return f"Token '{display_id}' not allowed. Your tokens are {prefix}1 to {prefix}{count}."
    return None


def _existing_tokens(user_id: int) -> set:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT displayId FROM products WHERE user_id=%s", (int(user_id),))
        rows = cur.fetchall()
        cur.close()
        return {str(r[0]).strip().upper() for r in rows if r[0] is not None}
    finally:
        conn.close()


@router.get("/config")
def tag_config(current: dict = Depends(get_current_user)):
    user_id = current["id"]
    prefix, count = get_tag_config(user_id)
    if not prefix:
        return {"success": True, "prefix": None, "count": 0, "created": 0}
    wanted = {f"{prefix}{i}" for i in range(1, count + 1)}
    created = len(wanted & _existing_tokens(user_id))
    return {"success": True, "prefix": prefix, "count": count, "created": created}


@router.post("/generate")
def generate_tags(current: dict = Depends(get_current_user)):
    """Create every missing token PREFIX1..PREFIXcount for the logged-in user."""
    user_id = current["id"]
    prefix, count = get_tag_config(user_id)
    if not prefix or count < 1:
        raise HTTPException(status_code=400, detail="No tags are assigned to this user")

    existing = _existing_tokens(user_id)
    missing: List[str] = [
        f"{prefix}{i}" for i in range(1, count + 1) if f"{prefix}{i}" not in existing
    ]

    if missing:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.executemany(
                "INSERT INTO products (displayId, itemName, day, meal, time, calories, "
                "contents, description, user_id, food_type) "
                "VALUES (%s, %s, '', '', '', '', '', '', %s, NULL)",
                [(t, t, int(user_id)) for t in missing],
            )
            conn.commit()
            cur.close()
        finally:
            conn.close()

    return {
        "success": True,
        "prefix": prefix,
        "count": count,
        "created": len(missing),
        "already_existed": count - len(missing),
    }
