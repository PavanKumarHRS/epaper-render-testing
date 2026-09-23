import mysql.connector
import os


# ============================================================
# MYSQL CONFIGURATION
# ============================================================

MYSQL_HOST = "10.0.0.26"
MYSQL_PORT = 3306
MYSQL_USER = "admin"
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_DATABASE = "epaper"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
    )


# ============================================================
# GET ALL PRODUCTS
# ============================================================

def get_all_products():
    conn = get_connection()

    try:
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                Id,
                displayId,
                itemName,
                day,
                meal,
                time,
                calories,
                contents,
                description,
                send_status,
                created_at
            FROM products
            ORDER BY Id ASC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


# ============================================================
# GET PRODUCT BY ID
# ============================================================

def get_product_by_id(product_id: int):
    conn = get_connection()

    try:
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                Id,
                displayId,
                itemName,
                day,
                meal,
                time,
                calories,
                contents,
                description,
                send_status,
                created_at
            FROM products
            WHERE Id = %s
        """, (product_id,))

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()


# ============================================================
# ADD PRODUCT
# ============================================================

def add_product(
    displayId,
    itemName,
    day,
    meal,
    time,
    calories,
    contents,
    description
):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO products (
                displayId,
                itemName,
                day,
                meal,
                time,
                calories,
                contents,
                description
            )
            VALUES (
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s
            )
        """, (
            displayId,
            itemName,
            day,
            meal,
            time,
            calories,
            contents,
            description
        ))

        conn.commit()

        return cursor.lastrowid

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ============================================================
# UPDATE PRODUCT
# ============================================================

def update_product(
    product_id,
    displayId,
    itemName,
    day,
    meal,
    time,
    calories,
    contents,
    description
):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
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
        """, (
            displayId,
            itemName,
            day,
            meal,
            time,
            calories,
            contents,
            description,
            product_id
        ))

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ============================================================
# DELETE SINGLE PRODUCT
# ============================================================

def delete_product(product_id: int):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM products
            WHERE Id = %s
        """, (product_id,))

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ============================================================
# DELETE MULTIPLE PRODUCTS
# ============================================================

def delete_products(ids: list):
    if not ids:
        return

    conn = get_connection()

    try:
        cursor = conn.cursor()

        placeholders = ",".join(["%s"] * len(ids))

        sql = f"""
            DELETE FROM products
            WHERE Id IN ({placeholders})
        """

        cursor.execute(sql, tuple(ids))

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
