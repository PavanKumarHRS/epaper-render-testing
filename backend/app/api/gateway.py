"""
Gateway (ESP) presence.

POST /api/gateway/heartbeat   ESP posts {"gateway_name": "..."} about once per second
GET  /api/gateway/status      UI asks: is MY gateway online?  (?user_id=)

users.gateway_name  -> which gateway belongs to which user (already assigned)
gateway_status      -> last time each gateway was heard from (this file creates it)
"""
from __future__ import annotations

import os
from typing import Optional, Tuple

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.services.database import get_connection

router = APIRouter(prefix="/api/gateway", tags=["Gateway"])

# A gateway counts as online if it posted within this many seconds.
# The ESP posts every ~1 s, so 5 s tolerates a few lost requests.
GATEWAY_ONLINE_SECONDS = int(os.getenv("GATEWAY_ONLINE_SECONDS", "5"))

_table_ready = False


class HeartbeatRequest(BaseModel):
    gateway_name: str = Field(..., min_length=1, max_length=64)


# --------------------------------------------------------------------------
# DB helpers
# --------------------------------------------------------------------------

def ensure_gateway_table() -> None:
    global _table_ready
    if _table_ready:
        return
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS gateway_status (
                gateway_name VARCHAR(64) NOT NULL PRIMARY KEY,
                last_seen    TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
        cur.close()
        _table_ready = True
    finally:
        conn.close()


def get_user_gateway(user_id: int) -> Optional[str]:
    """users.gateway_name for this user, or None if none is assigned."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT gateway_name FROM users WHERE id=%s", (int(user_id),))
        row = cur.fetchone()
        cur.close()
        name = (row[0] or "").strip() if row else ""
        return name or None
    finally:
        conn.close()


def is_gateway_online(gateway_name: str) -> bool:
    ensure_gateway_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Compare with the DB's own clock so the app server's clock does not matter.
        cur.execute(
            "SELECT 1 FROM gateway_status "
            "WHERE gateway_name=%s AND last_seen >= (NOW() - INTERVAL %s SECOND)",
            (gateway_name, GATEWAY_ONLINE_SECONDS),
        )
        online = cur.fetchone() is not None
        cur.close()
        return online
    finally:
        conn.close()


def resolve_user_gateway(user_id: Optional[int]) -> Tuple[Optional[str], Optional[str]]:
    """
    Used when the user clicks Send.
    Returns (gateway_name, None) when the user's gateway is assigned AND has
    posted recently, otherwise (None, "reason for the UI").
    """
    if user_id is None:
        return None, "user_id required"
    name = get_user_gateway(user_id)
    if not name:
        return None, "No gateway is assigned to this user"
    if not is_gateway_online(name):
        return None, f"Gateway '{name}' is offline. Check that it is powered and on WiFi."
    return name, None


# --------------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------------

@router.post("/heartbeat")
def heartbeat(req: HeartbeatRequest):
    """ESP calls this about once per second with its gateway_name."""
    name = req.gateway_name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="gateway_name required")

    ensure_gateway_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Only gateways that are assigned to a user are accepted.
        cur.execute("SELECT 1 FROM users WHERE gateway_name=%s LIMIT 1", (name,))
        if cur.fetchone() is None:
            cur.close()
            raise HTTPException(status_code=404, detail="Unknown gateway_name")

        cur.execute(
            "INSERT INTO gateway_status (gateway_name, last_seen) VALUES (%s, NOW()) "
            "ON DUPLICATE KEY UPDATE last_seen = NOW()",
            (name,),
        )
        conn.commit()
        cur.close()
        return {"success": True, "gateway_name": name}
    finally:
        conn.close()


@router.get("/status")
def gateway_status(user_id: int = Query(...)):
    """For the UI: shows the user's gateway and whether it is online."""
    name = get_user_gateway(user_id)
    if not name:
        return {"success": True, "gateway_name": None, "online": False}
    return {"success": True, "gateway_name": name, "online": is_gateway_online(name)}
