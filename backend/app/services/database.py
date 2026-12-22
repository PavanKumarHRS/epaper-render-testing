#claod code for logo and bg
from __future__ import annotations

import os
import threading
import time
from typing import Optional, List, Any

import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()

# OCI production defaults. Override with .env on local Mac.
MYSQL_HOST = os.getenv("MYSQL_HOST", "10.0.0.26")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "admin")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "epaper")


_CONNECT_ARGS = dict(
    host=MYSQL_HOST,
    port=MYSQL_PORT,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD,
    database=MYSQL_DATABASE,
)

# Connections are reused instead of opened for every query (the old code opened one per call).
# conn.close() everywhere in the code now hands the connection back to the pool.
MYSQL_POOL_SIZE = int(os.getenv("MYSQL_POOL_SIZE", "10"))
_pool = None
_pool_lock = threading.Lock()


def _get_pool():
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                _pool = pooling.MySQLConnectionPool(
                    pool_name="epaper",
                    pool_size=max(1, min(MYSQL_POOL_SIZE, 32)),
                    pool_reset_session=True,  # rolls back any open transaction when handed back
                    **_CONNECT_ARGS,
                )
    return _pool


_last_pool_warning = 0.0


def _warn_pool_exhausted() -> None:
    """Log at most once a minute (a busy moment must not flood the log)."""
    global _last_pool_warning
    now = time.time()
    if now - _last_pool_warning > 60:
        _last_pool_warning = now
        print(
            f"[db] connection pool ({MYSQL_POOL_SIZE}) exhausted - using direct connections. "
            "Raise MYSQL_POOL_SIZE if this repeats.",
            flush=True,
        )


def get_connection():
    try:
        conn = _get_pool().get_connection()
        if not conn.is_connected():  # MySQL closed an idle connection
            conn.reconnect(attempts=2, delay=0)
        return conn
    except mysql.connector.errors.PoolError:
        # Pool exhausted: never fail the request, open a plain connection instead.
        _warn_pool_exhausted()
        return mysql.connector.connect(**_CONNECT_ARGS)


def get_all_products(user_id: Optional[int] = None) -> List[dict]:
    """
    user_id=None → all products
    user_id=int  → only that user's products
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)

        if user_id is not None:
            cursor.execute(
                """
                SELECT
                    Id, displayId, itemName, day, meal, time,
                    calories, contents, description, send_status,
                    created_at, user_id, food_type
                FROM products
                WHERE user_id = %s
                ORDER BY Id ASC
                """,
                (int(user_id),),
            )
        else:
            cursor.execute(
                """
                SELECT
                    Id, displayId, itemName, day, meal, time,
                    calories, contents, description, send_status,
                    created_at, user_id, food_type
                FROM products
                ORDER BY Id ASC
                """
            )

        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_product_by_id(product_id: int) -> Optional[dict]:
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                Id, displayId, itemName, day, meal, time,
                calories, contents, description, send_status,
                created_at, user_id, food_type
            FROM products
            WHERE Id = %s
            """,
            (int(product_id),),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def add_product(
    displayId,
    itemName,
    day=None,
    meal=None,
    time=None,
    calories=None,
    contents=None,
    description=None,
    user_id: Optional[int] = None,
    food_type=None,
) -> int:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO products (
                displayId,
                itemName,
                day,
                meal,
                time,
                calories,
                contents,
                description,
                user_id,
                food_type
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                displayId,
                itemName,
                day,
                meal,
                time,
                calories,
                contents,
                description,
                user_id,
                food_type,
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def update_product(
    product_id,
    displayId,
    itemName,
    day=None,
    meal=None,
    time=None,
    calories=None,
    contents=None,
    description=None,
    food_type=None,
) -> None:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE products
            SET
                displayId = %s,
                itemName = %s,
                day = %s,
                meal = %s,
                time = %s,
                calories = %s,
                contents = %s,
                description = %s,
                food_type = COALESCE(%s, food_type)
            WHERE Id = %s
            """,
            (
                displayId,
                itemName,
                day,
                meal,
                time,
                calories,
                contents,
                description,
                food_type,
                int(product_id),
            ),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def update_send_status_db(
    status: str,
    product_id: Optional[int] = None,
    token_id: Optional[str] = None,
) -> int:
    """
    Optional helper for send_status updates.
    Returns affected row count.
    """
    if status not in ("success", "failed", "pending"):
        return 0
    if product_id is None and not token_id:
        return 0

    conn = get_connection()
    try:
        cursor = conn.cursor()
        if product_id is not None:
            cursor.execute(
                "UPDATE products SET send_status=%s WHERE Id=%s",
                (status, int(product_id)),
            )
        else:
            cursor.execute(
                "UPDATE products SET send_status=%s WHERE displayId=%s",
                (status, str(token_id).strip()),
            )
        conn.commit()
        return int(cursor.rowcount or 0)
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def delete_product(product_id: int) -> None:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE Id = %s", (int(product_id),))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def delete_products(ids: List[Any]) -> None:
    if not ids:
        return

    clean_ids = [int(x) for x in ids]
    conn = get_connection()
    try:
        cursor = conn.cursor()
        placeholders = ",".join(["%s"] * len(clean_ids))
        sql = f"DELETE FROM products WHERE Id IN ({placeholders})"
        cursor.execute(sql, tuple(clean_ids))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def ensure_food_type_column() -> None:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s
              AND TABLE_NAME = 'products'
              AND COLUMN_NAME = 'food_type'
            """,
            (MYSQL_DATABASE,),
        )
        exists = cursor.fetchone()[0] > 0
        if not exists:
            cursor.execute(
                "ALTER TABLE products ADD COLUMN food_type VARCHAR(10) NULL"
            )
            conn.commit()
    finally:
        cursor.close()
        conn.close()