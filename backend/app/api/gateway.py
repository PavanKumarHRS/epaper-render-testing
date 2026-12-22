"""
Gateway (ESP) presence - a user can own SEVERAL gateways.

user_gateways    which gateway belongs to which user (many per user)
gateway_status   last time each gateway was heard from

POST /api/gateway/heartbeat   ESP posts {"gateway_name": "..."} about once per second
GET  /api/gateway/list        UI: this user's gateways + online flag   (?user_id=)
GET  /api/gateway/status      first gateway of the user (kept for older UI code)
"""
from __future__ import annotations

import os
from typing import List, Optional, Tuple

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.security import get_current_user, require_gateway_key
from app.services.database import get_connection

router = APIRouter(prefix="/api/gateway", tags=["Gateway"])

# Online = posted within this many seconds (ESP posts every ~1 s).
GATEWAY_ONLINE_SECONDS = int(os.getenv("GATEWAY_ONLINE_SECONDS", "5"))

_table_ready = False


class HeartbeatRequest(BaseModel):
    gateway_name: str = Field(..., min_length=1, max_length=64)


# --------------------------------------------------------------------------
# Tables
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
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS user_gateways (
                id           INT AUTO_INCREMENT PRIMARY KEY,
                user_id      INT         NOT NULL,
                gateway_name VARCHAR(64) NOT NULL,
                label        VARCHAR(100) NULL,
                UNIQUE KEY uq_gateway_name (gateway_name),
                KEY idx_user (user_id)
            )
            """
        )
        conn.commit()

        # One-time carry-over of the older single users.gateway_name column
        # (ignored if that column does not exist).
        try:
            cur.execute(
                "INSERT IGNORE INTO user_gateways (user_id, gateway_name) "
                "SELECT id, TRIM(gateway_name) FROM users "
                "WHERE gateway_name IS NOT NULL AND TRIM(gateway_name) <> ''"
            )
            conn.commit()
        except Exception:
            conn.rollback()

        cur.close()
        _table_ready = True
    finally:
        conn.close()


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def get_user_gateways(user_id: int) -> List[dict]:
    """All gateways of a user with an online flag."""
    ensure_gateway_table()
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        # Use the DB clock for the comparison so app-server time does not matter.
        cur.execute(
            """
            SELECT g.gateway_name, g.label,
                   (s.last_seen IS NOT NULL
                    AND s.last_seen >= (NOW() - INTERVAL %s SECOND)) AS online
            FROM user_gateways g
            LEFT JOIN gateway_status s ON s.gateway_name = g.gateway_name
            WHERE g.user_id = %s
            ORDER BY g.id
            """,
            (GATEWAY_ONLINE_SECONDS, int(user_id)),
        )
        rows = cur.fetchall()
        cur.close()
        return [
            {
                "gateway_name": r["gateway_name"],
                "label": r["label"] or r["gateway_name"],
                "online": bool(r["online"]),
            }
            for r in rows
        ]
    finally:
        conn.close()


def resolve_user_gateway(
    user_id: Optional[int], gateway_name: Optional[str] = None
) -> Tuple[Optional[str], Optional[str]]:
    """
    Send click. Returns (gateway_name, None) when the chosen gateway belongs to
    the user AND has posted recently, otherwise (None, "reason for the UI").

    gateway_name given  -> must be one of the user's gateways
    gateway_name empty  -> allowed only if the user has exactly one gateway
    """
    if user_id is None:
        return None, "user_id required"

    gateways = get_user_gateways(user_id)
    if not gateways:
        return None, "No gateway is assigned to this user"

    wanted = (gateway_name or "").strip()
    if wanted:
        match = next((g for g in gateways if g["gateway_name"] == wanted), None)
        if match is None:
            return None, f"Gateway '{wanted}' does not belong to this user"
    elif len(gateways) == 1:
        match = gateways[0]
    else:
        return None, "Select a gateway first"

    if not match["online"]:
        return None, (
            f"Gateway '{match['gateway_name']}' is offline. "
            "Check that it is powered and on WiFi."
        )
    return match["gateway_name"], None


# --------------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------------

@router.post("/heartbeat", dependencies=[Depends(require_gateway_key)])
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
        cur.execute("SELECT 1 FROM user_gateways WHERE gateway_name=%s LIMIT 1", (name,))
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


@router.get("/list")
def gateway_list(current: dict = Depends(get_current_user)):
    """For the UI dropdown: every gateway of the logged-in user and whether it is online."""
    return {"success": True, "gateways": get_user_gateways(current["id"])}


@router.get("/status")
def gateway_status(current: dict = Depends(get_current_user)):
    gateways = get_user_gateways(current["id"])
    if not gateways:
        return {"success": True, "gateway_name": None, "online": False}
    first = gateways[0]
    return {"success": True, "gateway_name": first["gateway_name"], "online": first["online"]}
