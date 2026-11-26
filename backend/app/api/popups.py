# import hmac
# import json
# import os
# from datetime import datetime
# from typing import List, Optional
#
# from fastapi import APIRouter, Header, HTTPException, Query
# from pydantic import BaseModel
#
# from app.services.database import get_connection
#
# router = APIRouter()
#
# ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "")
#
# _tables_ready = False
#
#
# def ensure_popup_tables() -> None:
#     global _tables_ready
#     if _tables_ready:
#         return
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             """
#             CREATE TABLE IF NOT EXISTS app_popups (
#                 id          INT AUTO_INCREMENT PRIMARY KEY,
#                 title       VARCHAR(150) NOT NULL,
#                 message     TEXT NULL,
#                 features    TEXT NULL,
#                 image_url   VARCHAR(500) NULL,
#                 version     VARCHAR(32) NULL,
#                 button_text VARCHAR(50) NOT NULL DEFAULT 'Got it',
#                 button_link VARCHAR(500) NULL,
#                 is_active   TINYINT(1) NOT NULL DEFAULT 1,
#                 priority    INT NOT NULL DEFAULT 0,
#                 start_at    DATETIME NULL,
#                 end_at      DATETIME NULL,
#                 created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
#                 updated_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
#                             ON UPDATE CURRENT_TIMESTAMP,
#                 INDEX idx_active (is_active, priority)
#             )
#             """
#         )
#         cur.execute(
#             """
#             CREATE TABLE IF NOT EXISTS app_popup_views (
#                 id        INT AUTO_INCREMENT PRIMARY KEY,
#                 popup_id  INT NOT NULL,
#                 user_id   INT NOT NULL,
#                 seen_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
#                 UNIQUE KEY uq_popup_user (popup_id, user_id)
#             )
#             """
#         )
#         conn.commit()
#         cur.close()
#         _tables_ready = True
#     finally:
#         conn.close()
#
#
# class Feature(BaseModel):
#     title: str
#     description: str = ""
#     icon: Optional[str] = None
#
#
# class PopupIn(BaseModel):
#     title: str
#     description: Optional[str] = None
#     message: Optional[str] = None
#     features: List[Feature] = []
#     image_url: Optional[str] = None
#     version: Optional[str] = None
#     button_text: str = "Got it"
#     button_link: Optional[str] = None
#     is_active: bool = True
#     priority: int = 0
#     start_at: Optional[datetime] = None
#     end_at: Optional[datetime] = None
#
#
# class SeenIn(BaseModel):
#     user_id: int
#
#
# def require_admin(x_admin_key: str = Header(default="")) -> None:
#     if not ADMIN_API_KEY:
#         return
#     if not hmac.compare_digest(x_admin_key, ADMIN_API_KEY):
#         raise HTTPException(status_code=403, detail="Admin key required")
#
#
# def _row_to_popup(row: dict) -> dict:
#     try:
#         features = json.loads(row.get("features") or "[]")
#     except ValueError:
#         features = []
#     return {
#         "id": row["id"],
#         "title": row["title"],
#         "description": row.get("message") or "",
#         "message": row.get("message") or "",
#         "features": features,
#         "image_url": row.get("image_url"),
#         "version": row.get("version"),
#         "button_text": row.get("button_text") or "Got it",
#         "button_link": row.get("button_link"),
#         "is_active": bool(row.get("is_active")),
#         "priority": row.get("priority") or 0,
#         "start_at": row["start_at"].isoformat() if row.get("start_at") else None,
#         "end_at": row["end_at"].isoformat() if row.get("end_at") else None,
#     }
#
#
# @router.get("/popups/active")
# def get_active_popup(user_id: Optional[int] = Query(default=None)):
#     ensure_popup_tables()
#     conn = get_connection()
#     try:
#         cur = conn.cursor(dictionary=True)
#         cur.execute(
#             """
#             SELECT p.*
#             FROM app_popups p
#             WHERE p.is_active = 1
#               AND (p.start_at IS NULL OR p.start_at <= NOW())
#               AND (p.end_at IS NULL OR p.end_at >= NOW())
#               AND (
#                     %s IS NULL
#                     OR NOT EXISTS (
#                         SELECT 1 FROM app_popup_views v
#                         WHERE v.popup_id = p.id AND v.user_id = %s
#                     )
#               )
#             ORDER BY p.priority DESC, p.id DESC
#             LIMIT 1
#             """,
#             (user_id, user_id),
#         )
#         row = cur.fetchone()
#         cur.close()
#         return {"success": True, "popup": _row_to_popup(row) if row else None}
#     finally:
#         conn.close()
#
#
# @router.post("/popups/{popup_id}/seen")
# def mark_popup_seen(popup_id: int, body: SeenIn):
#     ensure_popup_tables()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "INSERT IGNORE INTO app_popup_views (popup_id, user_id) VALUES (%s, %s)",
#             (popup_id, body.user_id),
#         )
#         conn.commit()
#         cur.close()
#         return {"success": True}
#     finally:
#         conn.close()
#
#
# def _values(p: PopupIn):
#     return (
#         p.title.strip(),
#         p.description if p.description is not None else p.message,
#         json.dumps([f.model_dump() for f in p.features], ensure_ascii=False),
#         p.image_url,
#         p.version,
#         p.button_text,
#         p.button_link,
#         1 if p.is_active else 0,
#         p.priority,
#         p.start_at,
#         p.end_at,
#     )
#
#
# @router.get("/popups")
# def list_popups(x_admin_key: str = Header(default="")):
#     require_admin(x_admin_key)
#     ensure_popup_tables()
#     conn = get_connection()
#     try:
#         cur = conn.cursor(dictionary=True)
#         cur.execute("SELECT * FROM app_popups ORDER BY priority DESC, id DESC")
#         rows = cur.fetchall()
#         cur.close()
#         return {"success": True, "data": [_row_to_popup(r) for r in rows]}
#     finally:
#         conn.close()
#
#
# @router.post("/popups")
# def create_popup(popup: PopupIn, x_admin_key: str = Header(default="")):
#     require_admin(x_admin_key)
#     ensure_popup_tables()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             """
#             INSERT INTO app_popups
#               (title, message, features, image_url, version, button_text,
#                button_link, is_active, priority, start_at, end_at)
#             VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
#             """,
#             _values(popup),
#         )
#         conn.commit()
#         new_id = int(cur.lastrowid)
#         cur.close()
#         return {"success": True, "id": new_id}
#     finally:
#         conn.close()
#
#
# @router.put("/popups/{popup_id}")
# def update_popup(popup_id: int, popup: PopupIn, x_admin_key: str = Header(default="")):
#     require_admin(x_admin_key)
#     ensure_popup_tables()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             """
#             UPDATE app_popups SET
#               title=%s, message=%s, features=%s, image_url=%s, version=%s,
#               button_text=%s, button_link=%s, is_active=%s, priority=%s,
#               start_at=%s, end_at=%s
#             WHERE id=%s
#             """,
#             _values(popup) + (popup_id,),
#         )
#         conn.commit()
#         found = cur.rowcount > 0
#         cur.close()
#         if not found:
#             raise HTTPException(status_code=404, detail="Popup not found")
#         return {"success": True}
#     finally:
#         conn.close()
#
#
# @router.delete("/popups/{popup_id}")
# def delete_popup(popup_id: int, x_admin_key: str = Header(default="")):
#     require_admin(x_admin_key)
#     ensure_popup_tables()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute("DELETE FROM app_popup_views WHERE popup_id=%s", (popup_id,))
#         cur.execute("DELETE FROM app_popups WHERE id=%s", (popup_id,))
#         conn.commit()
#         cur.close()
#         return {"success": True}
#     finally:
#         conn.close()


# app/api/popups.py
import hmac
import json
import os
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel

from app.services.database import get_connection

router = APIRouter()

ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "")

_tables_ready = False
_tables29_ready = False


# =============================================================================
# TABLES — 3.5 (app_popups / app_popup_views)
# =============================================================================
def ensure_popup_tables() -> None:
    global _tables_ready
    if _tables_ready:
        return
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS app_popups (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                title       VARCHAR(150) NOT NULL,
                message     TEXT NULL,
                features    TEXT NULL,
                image_url   VARCHAR(500) NULL,
                version     VARCHAR(32) NULL,
                button_text VARCHAR(50) NOT NULL DEFAULT 'Got it',
                button_link VARCHAR(500) NULL,
                is_active   TINYINT(1) NOT NULL DEFAULT 1,
                priority    INT NOT NULL DEFAULT 0,
                start_at    DATETIME NULL,
                end_at      DATETIME NULL,
                created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                            ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_active (is_active, priority)
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS app_popup_views (
                id        INT AUTO_INCREMENT PRIMARY KEY,
                popup_id  INT NOT NULL,
                user_id   INT NOT NULL,
                seen_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY uq_popup_user (popup_id, user_id)
            )
            """
        )
        conn.commit()
        cur.close()
        _tables_ready = True
    finally:
        conn.close()


# =============================================================================
# TABLES — 2.9 (app_popups_29 / app_popup_views_29)
# =============================================================================
def ensure_popup29_tables() -> None:
    global _tables29_ready
    if _tables29_ready:
        return
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS app_popups_29 (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                title       VARCHAR(150) NOT NULL,
                message     TEXT NULL,
                features    TEXT NULL,
                image_url   VARCHAR(500) NULL,
                version     VARCHAR(32) NULL,
                button_text VARCHAR(50) NOT NULL DEFAULT 'Got it',
                button_link VARCHAR(500) NULL,
                is_active   TINYINT(1) NOT NULL DEFAULT 1,
                priority    INT NOT NULL DEFAULT 0,
                start_at    DATETIME NULL,
                end_at      DATETIME NULL,
                created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                            ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_active_29 (is_active, priority)
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS app_popup_views_29 (
                id        INT AUTO_INCREMENT PRIMARY KEY,
                popup_id  INT NOT NULL,
                user_id   INT NOT NULL,
                seen_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY uq_popup29_user (popup_id, user_id)
            )
            """
        )
        conn.commit()
        cur.close()
        _tables29_ready = True
    finally:
        conn.close()


def ensure_all_popup_tables() -> None:
    """Call from main.py startup."""
    ensure_popup_tables()
    ensure_popup29_tables()


# =============================================================================
# MODELS
# =============================================================================
class Feature(BaseModel):
    title: str
    description: str = ""
    icon: Optional[str] = None


# class PopupIn(BaseModel):
#     title: str
#     description: Optional[str] = None
#     message: Optional[str] = None
#     features: List[Feature] = []
#     image_url: Optional[str] = None
#     version: Optional[str] = None
#     button_text: str = "Got it"
#     button_link: Optional[str] = None
#     is_active: bool = True
#     priority: int = 0
#     start_at: Optional[datetime] = None
#     end_at: Optional[datetime] = None

class PopupIn(BaseModel):
    title: str
    description: Optional[str] = None
    message: Optional[str] = None
    features: List[Feature] = []
    image_url: Optional[str] = None
    version: Optional[str] = None          # Flutter / iOS
    version_android: Optional[str] = None  # Android
    button_text: str = "Got it"
    button_link: Optional[str] = None
    is_active: bool = True
    priority: int = 0
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None


class SeenIn(BaseModel):
    user_id: int


def require_admin(x_admin_key: str = Header(default="")) -> None:
    if not ADMIN_API_KEY:
        return
    if not hmac.compare_digest(x_admin_key, ADMIN_API_KEY):
        raise HTTPException(status_code=403, detail="Admin key required")


# def _row_to_popup(row: dict) -> dict:
#     try:
#         features = json.loads(row.get("features") or "[]")
#     except ValueError:
#         features = []
#     return {
#         "id": row["id"],
#         "title": row["title"],
#         "description": row.get("message") or "",
#         "message": row.get("message") or "",
#         "features": features,
#         "image_url": row.get("image_url"),
#         "version": row.get("version"),
#         "button_text": row.get("button_text") or "Got it",
#         "button_link": row.get("button_link"),
#         "is_active": bool(row.get("is_active")),
#         "priority": row.get("priority") or 0,
#         "start_at": row["start_at"].isoformat() if row.get("start_at") else None,
#         "end_at": row["end_at"].isoformat() if row.get("end_at") else None,
#     }


def _row_to_popup(row: dict) -> dict:
    try:
        features = json.loads(row.get("features") or "[]")
    except ValueError:
        features = []
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row.get("message") or "",
        "message": row.get("message") or "",
        "features": features,
        "image_url": row.get("image_url"),
        "version": row.get("version"),  # Flutter / iOS
        "version_android": row.get("version_android"),  # Android
        "button_text": row.get("button_text") or "Got it",
        "button_link": row.get("button_link"),
        "is_active": bool(row.get("is_active")),
        "priority": row.get("priority") or 0,
        "start_at": row["start_at"].isoformat() if row.get("start_at") else None,
        "end_at": row["end_at"].isoformat() if row.get("end_at") else None,
    }


# def _values(p: PopupIn):
#     return (
#         p.title.strip(),
#         p.description if p.description is not None else p.message,
#         json.dumps([f.model_dump() for f in p.features], ensure_ascii=False),
#         p.image_url,
#         p.version,
#         p.button_text,
#         p.button_link,
#         1 if p.is_active else 0,
#         p.priority,
#         p.start_at,
#         p.end_at,
#     )


def _values(p: PopupIn):
    return (
        p.title.strip(),
        p.description if p.description is not None else p.message,
        json.dumps([f.model_dump() for f in p.features], ensure_ascii=False),
        p.image_url,
        p.version,
        p.version_android,
        p.button_text,
        p.button_link,
        1 if p.is_active else 0,
        p.priority,
        p.start_at,
        p.end_at,
    )


# =============================================================================
# 3.5 — PUBLIC
# =============================================================================
@router.get("/popups/active")
def get_active_popup(user_id: Optional[int] = Query(default=None)):
    ensure_popup_tables()
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT p.*
            FROM app_popups p
            WHERE p.is_active = 1
              AND (p.start_at IS NULL OR p.start_at <= NOW())
              AND (p.end_at IS NULL OR p.end_at >= NOW())
              AND (
                    %s IS NULL
                    OR NOT EXISTS (
                        SELECT 1 FROM app_popup_views v
                        WHERE v.popup_id = p.id AND v.user_id = %s
                    )
              )
            ORDER BY p.priority DESC, p.id DESC
            LIMIT 1
            """,
            (user_id, user_id),
        )
        row = cur.fetchone()
        cur.close()
        return {"success": True, "popup": _row_to_popup(row) if row else None}
    finally:
        conn.close()


@router.post("/popups/{popup_id}/seen")
def mark_popup_seen(popup_id: int, body: SeenIn):
    ensure_popup_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT IGNORE INTO app_popup_views (popup_id, user_id) VALUES (%s, %s)",
            (popup_id, body.user_id),
        )
        conn.commit()
        cur.close()
        return {"success": True}
    finally:
        conn.close()


# =============================================================================
# 3.5 — ADMIN CRUD
# =============================================================================
@router.get("/popups")
def list_popups(x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup_tables()
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM app_popups ORDER BY priority DESC, id DESC")
        rows = cur.fetchall()
        cur.close()
        return {"success": True, "data": [_row_to_popup(r) for r in rows]}
    finally:
        conn.close()


@router.post("/popups")
def create_popup(popup: PopupIn, x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO app_popups
              (title, message, features, image_url, version, button_text,
               button_link, is_active, priority, start_at, end_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            _values(popup),
        )
        conn.commit()
        new_id = int(cur.lastrowid)
        cur.close()
        return {"success": True, "id": new_id}
    finally:
        conn.close()


@router.put("/popups/{popup_id}")
def update_popup(popup_id: int, popup: PopupIn, x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE app_popups SET
              title=%s, message=%s, features=%s, image_url=%s, version=%s,
              button_text=%s, button_link=%s, is_active=%s, priority=%s,
              start_at=%s, end_at=%s
            WHERE id=%s
            """,
            _values(popup) + (popup_id,),
        )
        conn.commit()
        found = cur.rowcount > 0
        cur.close()
        if not found:
            raise HTTPException(status_code=404, detail="Popup not found")
        return {"success": True}
    finally:
        conn.close()


@router.delete("/popups/{popup_id}")
def delete_popup(popup_id: int, x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM app_popup_views WHERE popup_id=%s", (popup_id,))
        cur.execute("DELETE FROM app_popups WHERE id=%s", (popup_id,))
        conn.commit()
        cur.close()
        return {"success": True}
    finally:
        conn.close()


# =============================================================================
# 2.9 — PUBLIC
# =============================================================================
@router.get("/popups29/active")
def get_active_popup_29(user_id: Optional[int] = Query(default=None)):
    ensure_popup29_tables()
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT p.*
            FROM app_popups_29 p
            WHERE p.is_active = 1
              AND (p.start_at IS NULL OR p.start_at <= NOW())
              AND (p.end_at IS NULL OR p.end_at >= NOW())
              AND (
                    %s IS NULL
                    OR NOT EXISTS (
                        SELECT 1 FROM app_popup_views_29 v
                        WHERE v.popup_id = p.id AND v.user_id = %s
                    )
              )
            ORDER BY p.priority DESC, p.id DESC
            LIMIT 1
            """,
            (user_id, user_id),
        )
        row = cur.fetchone()
        cur.close()
        return {"success": True, "popup": _row_to_popup(row) if row else None}
    finally:
        conn.close()


@router.post("/popups29/{popup_id}/seen")
def mark_popup29_seen(popup_id: int, body: SeenIn):
    ensure_popup29_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT IGNORE INTO app_popup_views_29 (popup_id, user_id) VALUES (%s, %s)",
            (popup_id, body.user_id),
        )
        conn.commit()
        cur.close()
        return {"success": True}
    finally:
        conn.close()


# =============================================================================
# 2.9 — ADMIN CRUD
# =============================================================================
@router.get("/popups29")
def list_popups_29(x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup29_tables()
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM app_popups_29 ORDER BY priority DESC, id DESC")
        rows = cur.fetchall()
        cur.close()
        return {"success": True, "data": [_row_to_popup(r) for r in rows]}
    finally:
        conn.close()


@router.post("/popups29")
def create_popup_29(popup: PopupIn, x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup29_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO app_popups_29
              (title, message, features, image_url, version, button_text,
               button_link, is_active, priority, start_at, end_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            _values(popup),
        )
        conn.commit()
        new_id = int(cur.lastrowid)
        cur.close()
        return {"success": True, "id": new_id}
    finally:
        conn.close()


@router.put("/popups29/{popup_id}")
def update_popup_29(popup_id: int, popup: PopupIn, x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup29_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE app_popups_29 SET
              title=%s, message=%s, features=%s, image_url=%s, version=%s,
              button_text=%s, button_link=%s, is_active=%s, priority=%s,
              start_at=%s, end_at=%s
            WHERE id=%s
            """,
            _values(popup) + (popup_id,),
        )
        conn.commit()
        found = cur.rowcount > 0
        cur.close()
        if not found:
            raise HTTPException(status_code=404, detail="Popup29 not found")
        return {"success": True}
    finally:
        conn.close()


@router.delete("/popups29/{popup_id}")
def delete_popup_29(popup_id: int, x_admin_key: str = Header(default="")):
    require_admin(x_admin_key)
    ensure_popup29_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM app_popup_views_29 WHERE popup_id=%s", (popup_id,))
        cur.execute("DELETE FROM app_popups_29 WHERE id=%s", (popup_id,))
        conn.commit()
        cur.close()
        return {"success": True}
    finally:
        conn.close()