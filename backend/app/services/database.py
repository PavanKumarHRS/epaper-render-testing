# # import mysql.connector
# # import os
# #
# # MYSQL_HOST = "10.0.0.26"
# # MYSQL_PORT = 3306
# # MYSQL_USER = "admin"
# # MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
# # MYSQL_DATABASE = "epaper"
# #
# # def get_connection():
# #     return mysql.connector.connect(
# #         host=MYSQL_HOST,
# #         port=MYSQL_PORT,
# #         user=MYSQL_USER,
# #         password=MYSQL_PASSWORD,
# #         database=MYSQL_DATABASE,
# #     )
#
#
# # import mysql.connector
# # import os
# # from dotenv import load_dotenv
# #
# # load_dotenv()
# #
# # # Local dev defaults (Mac). On OCI, set env vars or change defaults.
# # MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
# # MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
# # MYSQL_USER = os.getenv("MYSQL_USER", "admin")
# # MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "admin123")
# # MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "epaper")
# #
# #
# # def get_connection():
# #     return mysql.connector.connect(
# #         host=MYSQL_HOST,
# #         port=MYSQL_PORT,
# #         user=MYSQL_USER,
# #         password=MYSQL_PASSWORD,
# #         database=MYSQL_DATABASE,
# #     )
# #
# #
# # # def get_all_products():
# # #     conn = get_connection()
# # #
# # #     try:
# # #         cursor = conn.cursor(dictionary=True)
# # #
# # #         cursor.execute("""
# # #             SELECT
# # #                 Id,
# # #                 displayId,
# # #                 itemName,
# # #                 day,
# # #                 meal,
# # #                 time,
# # #                 calories,
# # #                 contents,
# # #                 description,
# # #                 send_status,
# # #                 created_at
# # #             FROM products
# # #             ORDER BY Id ASC
# # #         """)
# # #
# # #         return cursor.fetchall()
# # #
# # #     finally:
# # #         cursor.close()
# # #         conn.close()
# #
# # def get_all_products(user_id: int):
# #     conn = get_connection()
# #     try:
# #         cursor = conn.cursor(dictionary=True)
# #         cursor.execute("""
# #             SELECT Id, displayId, itemName, day, meal, time,
# #                    calories, contents, description, send_status, created_at
# #             FROM products
# #             WHERE user_id = %s
# #             ORDER BY Id ASC
# #         """, (user_id,))
# #         return cursor.fetchall()
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# # def get_product_by_id(product_id: int):
# #     conn = get_connection()
# #
# #     try:
# #         cursor = conn.cursor(dictionary=True)
# #
# #         cursor.execute("""
# #             SELECT
# #                 Id,
# #                 displayId,
# #                 itemName,
# #                 day,
# #                 meal,
# #                 time,
# #                 calories,
# #                 contents,
# #                 description,
# #                 send_status,
# #                 created_at
# #             FROM products
# #             WHERE Id = %s
# #         """, (product_id,))
# #
# #         return cursor.fetchone()
# #
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# # def add_product(
# #     displayId,
# #     itemName,
# #     day,
# #     meal,
# #     time,
# #     calories,
# #     contents,
# #     description
# # ):
# #     conn = get_connection()
# #
# #     try:
# #         cursor = conn.cursor()
# #
# #         cursor.execute("""
# #             INSERT INTO products (
# #                 displayId,
# #                 itemName,
# #                 day,
# #                 meal,
# #                 time,
# #                 calories,
# #                 contents,
# #                 description
# #             )
# #             VALUES (
# #                 %s,
# #                 %s,
# #                 %s,
# #                 %s,
# #                 %s,
# #                 %s,
# #                 %s,
# #                 %s
# #             )
# #         """, (
# #             displayId,
# #             itemName,
# #             day,
# #             meal,
# #             time,
# #             calories,
# #             contents,
# #             description
# #         ))
# #
# #         conn.commit()
# #
# #         return cursor.lastrowid
# #
# #     except Exception:
# #         conn.rollback()
# #         raise
# #
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# # def update_product(
# #     product_id,
# #     displayId,
# #     itemName,
# #     day,
# #     meal,
# #     time,
# #     calories,
# #     contents,
# #     description
# # ):
# #     conn = get_connection()
# #
# #     try:
# #         cursor = conn.cursor()
# #
# #         cursor.execute("""
# #             UPDATE products
# #             SET
# #                 displayId = %s,
# #                 itemName = %s,
# #                 day = %s,
# #                 meal = %s,
# #                 time = %s,
# #                 calories = %s,
# #                 contents = %s,
# #                 description = %s
# #             WHERE Id = %s
# #         """, (
# #             displayId,
# #             itemName,
# #             day,
# #             meal,
# #             time,
# #             calories,
# #             contents,
# #             description,
# #             product_id
# #         ))
# #
# #         conn.commit()
# #
# #     except Exception:
# #         conn.rollback()
# #         raise
# #
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# # def delete_product(product_id: int):
# #     conn = get_connection()
# #
# #     try:
# #         cursor = conn.cursor()
# #
# #         cursor.execute("""
# #             DELETE FROM products
# #             WHERE Id = %s
# #         """, (product_id,))
# #
# #         conn.commit()
# #
# #     except Exception:
# #         conn.rollback()
# #         raise
# #
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# # def delete_products(ids: list):
# #     if not ids:
# #         return
# #
# #     conn = get_connection()
# #
# #     try:
# #         cursor = conn.cursor()
# #
# #         placeholders = ",".join(["%s"] * len(ids))
# #
# #         sql = f"""
# #             DELETE FROM products
# #             WHERE Id IN ({placeholders})
# #         """
# #
# #         cursor.execute(sql, tuple(ids))
# #
# #         conn.commit()
# #
# #     except Exception:
# #         conn.rollback()
# #         raise
# #
# #     finally:
# #         cursor.close()
# #         conn.close()
#
#
# #local run
# # import mysql.connector
# # import os
# # from dotenv import load_dotenv
# #
# # load_dotenv()
# #
# # # Local dev defaults (Mac). On OCI, set env vars or change defaults.
# # MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
# # MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
# # MYSQL_USER = os.getenv("MYSQL_USER", "admin")
# # MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "admin123")
# # MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "epaper")
# #
# #
# # def get_connection():
# #     return mysql.connector.connect(
# #         host=MYSQL_HOST,
# #         port=MYSQL_PORT,
# #         user=MYSQL_USER,
# #         password=MYSQL_PASSWORD,
# #         database=MYSQL_DATABASE,
# #     )
# #
# #
# # def get_all_products(user_id=None):
# #     """
# #     user_id=None  → return all products (local/dev)
# #     user_id=int   → return only that user's products
# #     """
# #     conn = get_connection()
# #     try:
# #         cursor = conn.cursor(dictionary=True)
# #
# #         if user_id is not None:
# #             cursor.execute(
# #                 """
# #                 SELECT
# #                     Id, displayId, itemName, day, meal, time,
# #                     calories, contents, description, send_status, created_at, user_id
# #                 FROM products
# #                 WHERE user_id = %s
# #                 ORDER BY Id ASC
# #                 """,
# #                 (user_id,),
# #             )
# #         else:
# #             cursor.execute(
# #                 """
# #                 SELECT
# #                     Id, displayId, itemName, day, meal, time,
# #                     calories, contents, description, send_status, created_at, user_id
# #                 FROM products
# #                 ORDER BY Id ASC
# #                 """
# #             )
# #
# #         return cursor.fetchall()
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# #
# # def get_product_by_id(product_id: int):
# #     conn = get_connection()
# #     try:
# #         cursor = conn.cursor(dictionary=True)
# #         cursor.execute(
# #             """
# #             SELECT
# #                 Id, displayId, itemName, day, meal, time,
# #                 calories, contents, description, send_status, created_at, user_id
# #             FROM products
# #             WHERE Id = %s
# #             """,
# #             (product_id,),
# #         )
# #         return cursor.fetchone()
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# #
# # def add_product(
# #     displayId,
# #     itemName,
# #     day,
# #     meal,
# #     time,
# #     calories,
# #     contents,
# #     description,
# #     user_id=None,
# # ):
# #     conn = get_connection()
# #     try:
# #         cursor = conn.cursor()
# #         cursor.execute(
# #             """
# #             INSERT INTO products (
# #                 displayId,
# #                 itemName,
# #                 day,
# #                 meal,
# #                 time,
# #                 calories,
# #                 contents,
# #                 description,
# #                 user_id
# #             )
# #             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
# #             """,
# #             (
# #                 displayId,
# #                 itemName,
# #                 day,
# #                 meal,
# #                 time,
# #                 calories,
# #                 contents,
# #                 description,
# #                 user_id,
# #             ),
# #         )
# #         conn.commit()
# #         return cursor.lastrowid
# #     except Exception:
# #         conn.rollback()
# #         raise
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# #
# # def update_product(
# #     product_id,
# #     displayId,
# #     itemName,
# #     day,
# #     meal,
# #     time,
# #     calories,
# #     contents,
# #     description,
# # ):
# #     conn = get_connection()
# #     try:
# #         cursor = conn.cursor()
# #         cursor.execute(
# #             """
# #             UPDATE products
# #             SET
# #                 displayId = %s,
# #                 itemName = %s,
# #                 day = %s,
# #                 meal = %s,
# #                 time = %s,
# #                 calories = %s,
# #                 contents = %s,
# #                 description = %s
# #             WHERE Id = %s
# #             """,
# #             (
# #                 displayId,
# #                 itemName,
# #                 day,
# #                 meal,
# #                 time,
# #                 calories,
# #                 contents,
# #                 description,
# #                 product_id,
# #             ),
# #         )
# #         conn.commit()
# #     except Exception:
# #         conn.rollback()
# #         raise
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# #
# # def delete_product(product_id: int):
# #     conn = get_connection()
# #     try:
# #         cursor = conn.cursor()
# #         cursor.execute("DELETE FROM products WHERE Id = %s", (product_id,))
# #         conn.commit()
# #     except Exception:
# #         conn.rollback()
# #         raise
# #     finally:
# #         cursor.close()
# #         conn.close()
# #
# #
# # def delete_products(ids: list):
# #     if not ids:
# #         return
# #
# #     conn = get_connection()
# #     try:
# #         cursor = conn.cursor()
# #         placeholders = ",".join(["%s"] * len(ids))
# #         sql = f"DELETE FROM products WHERE Id IN ({placeholders})"
# #         cursor.execute(sql, tuple(ids))
# #         conn.commit()
# #     except Exception:
# #         conn.rollback()
# #         raise
# #     finally:
# #         cursor.close()
# #         conn.close()
#
#
# import mysql.connector
# import os
# from dotenv import load_dotenv
#
# load_dotenv()
#
# # OCI defaults. Local Mac can override with .env
# MYSQL_HOST = os.getenv("MYSQL_HOST", "10.0.0.26")
# MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
# MYSQL_USER = os.getenv("MYSQL_USER", "admin")
# MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
# MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "epaper")
#
#
# def get_connection():
#     return mysql.connector.connect(
#         host=MYSQL_HOST,
#         port=MYSQL_PORT,
#         user=MYSQL_USER,
#         password=MYSQL_PASSWORD,
#         database=MYSQL_DATABASE,
#     )
#
#
# def get_all_products(user_id=None):
#     """
#     user_id=None  → return all products
#     user_id=int   → return only that user's products
#     """
#     conn = get_connection()
#     try:
#         cursor = conn.cursor(dictionary=True)
#
#         if user_id is not None:
#             cursor.execute(
#                 """
#                 SELECT
#                     Id, displayId, itemName, day, meal, time,
#                     calories, contents, description, send_status, created_at, user_id
#                 FROM products
#                 WHERE user_id = %s
#                 ORDER BY Id ASC
#                 """,
#                 (user_id,),
#             )
#         else:
#             cursor.execute(
#                 """
#                 SELECT
#                     Id, displayId, itemName, day, meal, time,
#                     calories, contents, description, send_status, created_at, user_id
#                 FROM products
#                 ORDER BY Id ASC
#                 """
#             )
#
#         return cursor.fetchall()
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def get_product_by_id(product_id: int):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor(dictionary=True)
#         cursor.execute(
#             """
#             SELECT
#                 Id, displayId, itemName, day, meal, time,
#                 calories, contents, description, send_status, created_at, user_id
#             FROM products
#             WHERE Id = %s
#             """,
#             (product_id,),
#         )
#         return cursor.fetchone()
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def add_product(
#     displayId,
#     itemName,
#     day,
#     meal,
#     time,
#     calories,
#     contents,
#     description,
#     user_id=None,
# ):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         cursor.execute(
#             """
#             INSERT INTO products (
#                 displayId,
#                 itemName,
#                 day,
#                 meal,
#                 time,
#                 calories,
#                 contents,
#                 description,
#                 user_id
#             )
#             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
#             """,
#             (
#                 displayId,
#                 itemName,
#                 day,
#                 meal,
#                 time,
#                 calories,
#                 contents,
#                 description,
#                 user_id,
#             ),
#         )
#         conn.commit()
#         return cursor.lastrowid
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def update_product(
#     product_id,
#     displayId,
#     itemName,
#     day,
#     meal,
#     time,
#     calories,
#     contents,
#     description,
# ):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         cursor.execute(
#             """
#             UPDATE products
#             SET
#                 displayId = %s,
#                 itemName = %s,
#                 day = %s,
#                 meal = %s,
#                 time = %s,
#                 calories = %s,
#                 contents = %s,
#                 description = %s
#             WHERE Id = %s
#             """,
#             (
#                 displayId,
#                 itemName,
#                 day,
#                 meal,
#                 time,
#                 calories,
#                 contents,
#                 description,
#                 product_id,
#             ),
#         )
#         conn.commit()
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def delete_product(product_id: int):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         cursor.execute("DELETE FROM products WHERE Id = %s", (product_id,))
#         conn.commit()
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def delete_products(ids: list):
#     if not ids:
#         return
#
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         placeholders = ",".join(["%s"] * len(ids))
#         sql = f"DELETE FROM products WHERE Id IN ({placeholders})"
#         cursor.execute(sql, tuple(ids))
#         conn.commit()
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()



import mysql.connector
import os
from typing import Optional, List
from dotenv import load_dotenv

load_dotenv()

# OCI defaults. Local Mac can override with .env
MYSQL_HOST = os.getenv("MYSQL_HOST", "10.0.0.26")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "admin")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "epaper")


def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
    )


# ====================== PRODUCTS ======================

def get_all_products(user_id=None):
    """
    user_id=None  → return all products
    user_id=int   → return only that user's products
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)

        if user_id is not None:
            cursor.execute(
                """
                SELECT
                    Id, displayId, itemName, day, meal, time,
                    calories, contents, description, send_status, created_at, user_id
                FROM products
                WHERE user_id = %s
                ORDER BY Id ASC
                """,
                (user_id,),
            )
        else:
            cursor.execute(
                """
                SELECT
                    Id, displayId, itemName, day, meal, time,
                    calories, contents, description, send_status, created_at, user_id
                FROM products
                ORDER BY Id ASC
                """
            )

        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_product_by_id(product_id: int):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                Id, displayId, itemName, day, meal, time,
                calories, contents, description, send_status, created_at, user_id
            FROM products
            WHERE Id = %s
            """,
            (product_id,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def add_product(
    displayId,
    itemName,
    day,
    meal,
    time,
    calories,
    contents,
    description,
    user_id=None,
):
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
                user_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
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
            ),
        )
        conn.commit()
        return cursor.lastrowid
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
    day,
    meal,
    time,
    calories,
    contents,
    description,
):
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
                description = %s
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
                product_id,
            ),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def delete_product(product_id: int):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE Id = %s", (product_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def delete_products(ids: list):
    if not ids:
        return

    conn = get_connection()
    try:
        cursor = conn.cursor()
        placeholders = ",".join(["%s"] * len(ids))
        sql = f"DELETE FROM products WHERE Id IN ({placeholders})"
        cursor.execute(sql, tuple(ids))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


# ====================== ESP DEVICES ======================

def get_esp_id_by_user_id(user_id: int) -> Optional[str]:
    """Return first active esp_id for this user."""
    if not user_id:
        return None

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT esp_id
            FROM esp_devices
            WHERE user_id = %s AND is_active = 1
            ORDER BY id ASC
            LIMIT 1
            """,
            (int(user_id),),
        )
        row = cur.fetchone()
        return (row.get("esp_id") if row else None)
    finally:
        cur.close()
        conn.close()


def get_esp_devices_by_user_id(user_id: int) -> List[dict]:
    """Return all active ESPs for this user."""
    if not user_id:
        return []

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT id, user_id, esp_id, name, is_active, created_at
            FROM esp_devices
            WHERE user_id = %s AND is_active = 1
            ORDER BY id ASC
            """,
            (int(user_id),),
        )
        return cur.fetchall() or []
    finally:
        cur.close()
        conn.close()


def add_esp_device(user_id: int, esp_id: str, name: Optional[str] = None) -> int:
    """Add / upsert an ESP device for a user."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO esp_devices (user_id, esp_id, name, is_active)
            VALUES (%s, %s, %s, 1)
            ON DUPLICATE KEY UPDATE
                name = VALUES(name),
                is_active = 1
            """,
            (int(user_id), str(esp_id).strip(), name),
        )
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

# import mysql.connector
# import os
# from typing import Optional, List
# from dotenv import load_dotenv
#
# load_dotenv()
#
# # OCI defaults. Local Mac can override with .env
# MYSQL_HOST = os.getenv("MYSQL_HOST", "10.0.0.26")
# MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
# MYSQL_USER = os.getenv("MYSQL_USER", "admin")
# MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
# MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "epaper")
#
#
# def get_connection():
#     return mysql.connector.connect(
#         host=MYSQL_HOST,
#         port=MYSQL_PORT,
#         user=MYSQL_USER,
#         password=MYSQL_PASSWORD,
#         database=MYSQL_DATABASE,
#     )
#
#
# # ====================== PRODUCTS ======================
#
# def get_all_products(user_id=None):
#     """
#     user_id=None  → return all products
#     user_id=int   → return only that user's products
#     """
#     conn = get_connection()
#     try:
#         cursor = conn.cursor(dictionary=True)
#
#         if user_id is not None:
#             cursor.execute(
#                 """
#                 SELECT
#                     Id, displayId, itemName, day, meal, time,
#                     calories, contents, description, send_status, created_at, user_id
#                 FROM products
#                 WHERE user_id = %s
#                 ORDER BY Id ASC
#                 """,
#                 (user_id,),
#             )
#         else:
#             cursor.execute(
#                 """
#                 SELECT
#                     Id, displayId, itemName, day, meal, time,
#                     calories, contents, description, send_status, created_at, user_id
#                 FROM products
#                 ORDER BY Id ASC
#                 """
#             )
#
#         return cursor.fetchall()
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def get_product_by_id(product_id: int):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor(dictionary=True)
#         cursor.execute(
#             """
#             SELECT
#                 Id, displayId, itemName, day, meal, time,
#                 calories, contents, description, send_status, created_at, user_id
#             FROM products
#             WHERE Id = %s
#             """,
#             (int(product_id),),
#         )
#         return cursor.fetchone()
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def add_product(
#     displayId,
#     itemName,
#     day,
#     meal,
#     time,
#     calories,
#     contents,
#     description,
#     user_id=None,
# ):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         cursor.execute(
#             """
#             INSERT INTO products (
#                 displayId,
#                 itemName,
#                 day,
#                 meal,
#                 time,
#                 calories,
#                 contents,
#                 description,
#                 user_id
#             )
#             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
#             """,
#             (
#                 displayId,
#                 itemName,
#                 day,
#                 meal,
#                 time,
#                 calories,
#                 contents,
#                 description,
#                 user_id,
#             ),
#         )
#         conn.commit()
#         return cursor.lastrowid
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def update_product(
#     product_id,
#     displayId,
#     itemName,
#     day,
#     meal,
#     time,
#     calories,
#     contents,
#     description,
# ):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         cursor.execute(
#             """
#             UPDATE products
#             SET
#                 displayId = %s,
#                 itemName = %s,
#                 day = %s,
#                 meal = %s,
#                 time = %s,
#                 calories = %s,
#                 contents = %s,
#                 description = %s
#             WHERE Id = %s
#             """,
#             (
#                 displayId,
#                 itemName,
#                 day,
#                 meal,
#                 time,
#                 calories,
#                 contents,
#                 description,
#                 int(product_id),
#             ),
#         )
#         conn.commit()
#         print(f"[DB] UPDATE Id={product_id} rows={cursor.rowcount}", flush=True)
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def delete_product(product_id: int):
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         cursor.execute(
#             "DELETE FROM products WHERE Id = %s",
#             (int(product_id),),
#         )
#         conn.commit()
#         print(f"[DB] DELETE Id={product_id} rows={cursor.rowcount}", flush=True)
#         if cursor.rowcount == 0:
#             raise Exception(f"No product with Id={product_id}")
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()
#
#
# def delete_products(ids: list):
#     if not ids:
#         return
#
#     clean_ids = [int(x) for x in ids]
#     conn = get_connection()
#     try:
#         cursor = conn.cursor()
#         placeholders = ",".join(["%s"] * len(clean_ids))
#         sql = f"DELETE FROM products WHERE Id IN ({placeholders})"
#         cursor.execute(sql, tuple(clean_ids))
#         conn.commit()
#         print(f"[DB] DELETE bulk ids={clean_ids} rows={cursor.rowcount}", flush=True)
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cursor.close()
#         conn.close()
#
#
# # ====================== ESP DEVICES ======================
#
# def get_esp_id_by_user_id(user_id: int) -> Optional[str]:
#     """Return first active esp_id for this user."""
#     if not user_id:
#         return None
#
#     conn = get_connection()
#     try:
#         cur = conn.cursor(dictionary=True)
#         cur.execute(
#             """
#             SELECT esp_id
#             FROM esp_devices
#             WHERE user_id = %s AND is_active = 1
#             ORDER BY id ASC
#             LIMIT 1
#             """,
#             (int(user_id),),
#         )
#         row = cur.fetchone()
#         return (row.get("esp_id") if row else None)
#     finally:
#         cur.close()
#         conn.close()
#
#
# def get_esp_devices_by_user_id(user_id: int) -> List[dict]:
#     """Return all active ESPs for this user."""
#     if not user_id:
#         return []
#
#     conn = get_connection()
#     try:
#         cur = conn.cursor(dictionary=True)
#         cur.execute(
#             """
#             SELECT id, user_id, esp_id, name, is_active, created_at
#             FROM esp_devices
#             WHERE user_id = %s AND is_active = 1
#             ORDER BY id ASC
#             """,
#             (int(user_id),),
#         )
#         return cur.fetchall() or []
#     finally:
#         cur.close()
#         conn.close()
#
#
# def add_esp_device(user_id: int, esp_id: str, name: Optional[str] = None) -> int:
#     """Add / upsert an ESP device for a user."""
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             """
#             INSERT INTO esp_devices (user_id, esp_id, name, is_active)
#             VALUES (%s, %s, %s, 1)
#             ON DUPLICATE KEY UPDATE
#                 name = VALUES(name),
#                 is_active = 1
#             """,
#             (int(user_id), str(esp_id).strip(), name),
#         )
#         conn.commit()
#         return cur.lastrowid
#     except Exception:
#         conn.rollback()
#         raise
#     finally:
#         cur.close()
#         conn.close()