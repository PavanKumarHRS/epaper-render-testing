import oracledb


# ============================================================
# ORACLE CONFIGURATION
# ============================================================

ORACLE_USER = "ADMIN"
ORACLE_PASSWORD = "ORACLE_PASSWORD"

ORACLE_DSN = """(description=
    (retry_count=20)(retry_delay=3)
    (address=(protocol=tcps)(port=1522)
    (host=adb.ap-mumbai-1.oraclecloud.com))
    (connect_data=(service_name=g6977ac09b395b1_epaperdb_medium.adb.oraclecloud.com))
    (security=(ssl_server_dn_match=yes))
    )"""


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    return oracledb.connect(
        user=ORACLE_USER,
        password=ORACLE_PASSWORD,
        dsn=ORACLE_DSN,
    )


# ============================================================
# GET ALL PRODUCTS
# ============================================================

def get_all_products():
    conn = get_connection()

    try:
        cursor = conn.cursor()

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

        columns = [col[0] for col in cursor.description]

        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    finally:
        conn.close()


# ============================================================
# GET PRODUCT BY ID
# ============================================================

def get_product_by_id(product_id: int):
    conn = get_connection()

    try:
        cursor = conn.cursor()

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
            WHERE Id = :1
        """, [product_id])

        row = cursor.fetchone()

        if not row:
            return None

        columns = [col[0] for col in cursor.description]

        return dict(zip(columns, row))

    finally:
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

        new_id = cursor.var(int)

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
                :1,
                :2,
                :3,
                :4,
                :5,
                :6,
                :7,
                :8
            )
            RETURNING Id INTO :9
        """, [
            displayId,
            itemName,
            day,
            meal,
            time,
            calories,
            contents,
            description,
            new_id
        ])

        conn.commit()

        product_id = new_id.getvalue()[0]

        return product_id

    except Exception:
        conn.rollback()
        raise

    finally:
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
                displayId = :1,
                itemName = :2,
                day = :3,
                meal = :4,
                time = :5,
                calories = :6,
                contents = :7,
                description = :8
            WHERE Id = :9
        """, [
            displayId,
            itemName,
            day,
            meal,
            time,
            calories,
            contents,
            description,
            product_id
        ])

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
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
            WHERE Id = :1
        """, [product_id])

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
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

        placeholders = ",".join(
            f":{i + 1}"
            for i in range(len(ids))
        )

        sql = f"""
            DELETE FROM products
            WHERE Id IN ({placeholders})
        """

        cursor.execute(sql, ids)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
