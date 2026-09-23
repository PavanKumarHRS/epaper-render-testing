import sqlite3
from pathlib import Path
from datetime import datetime
import oracledb


# ============================================================
# CONFIG
# ============================================================

SQLITE_DB = Path("/home/ubuntu/flaskApp/backend/data/threecolor.db")

ORACLE_PASSWORD = "#Rpcloud2026"

ORACLE_DSN = """(description=
    (retry_count=20)(retry_delay=3)
    (address=(protocol=tcps)(port=1522)
    (host=adb.ap-mumbai-1.oraclecloud.com))
    (connect_data=(service_name=g6977ac09b395b1_epaperdb_medium.adb.oraclecloud.com))
    (security=(ssl_server_dn_match=yes))
    )"""


# ============================================================
# READ SQLITE
# ============================================================

sqlite_conn = sqlite3.connect(SQLITE_DB)
sqlite_conn.row_factory = sqlite3.Row

rows = sqlite_conn.execute("""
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
    ORDER BY Id
""").fetchall()

print(f"SQLite records found: {len(rows)}")


# ============================================================
# CONNECT ORACLE
# ============================================================

oracle_conn = oracledb.connect(
    user="ADMIN",
    password=ORACLE_PASSWORD,
    dsn=ORACLE_DSN,
)

oracle_cursor = oracle_conn.cursor()

print("Oracle connection successful!")


# ============================================================
# CHECK EXISTING ORACLE DATA
# ============================================================

oracle_cursor.execute("SELECT COUNT(*) FROM products")
existing_count = oracle_cursor.fetchone()[0]

print(f"Existing Oracle records: {existing_count}")

if existing_count > 0:
    print("Oracle PRODUCTS table is not empty.")
    print("Migration stopped to prevent duplicate records.")

    oracle_cursor.close()
    oracle_conn.close()
    sqlite_conn.close()

    raise SystemExit(1)


# ============================================================
# INSERT INTO ORACLE
# ============================================================

insert_sql = """
    INSERT INTO products (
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
    )
    VALUES (
        :1,
        :2,
        :3,
        :4,
        :5,
        :6,
        :7,
        :8,
        :9,
        :10,
        :11
    )
"""

inserted = 0

for row in rows:

    # Convert SQLite timestamp string to Python datetime
    created_at = None

    if row["created_at"]:
        created_at = datetime.strptime(
            row["created_at"],
            "%Y-%m-%d %H:%M:%S"
        )

    oracle_cursor.execute(
        insert_sql,
        (
            row["Id"],
            row["displayId"],
            row["itemName"],
            row["day"],
            row["meal"],
            row["time"],
            row["calories"],
            row["contents"],
            row["description"],
            row["send_status"],
            created_at,
        )
    )

    inserted += 1

    print(
        f"Migrated product ID: {row['Id']} "
        f"({row['displayId']})"
    )


# ============================================================
# COMMIT
# ============================================================

oracle_conn.commit()

print()
print(f"Successfully migrated: {inserted} records")


# ============================================================
# VERIFY COUNT
# ============================================================

oracle_cursor.execute("SELECT COUNT(*) FROM products")

oracle_count = oracle_cursor.fetchone()[0]

print(f"Oracle product count: {oracle_count}")


# ============================================================
# VERIFY DATA
# ============================================================

oracle_cursor.execute("""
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
    ORDER BY Id
""")

print("\nOracle records:")

for row in oracle_cursor.fetchall():
    print(row)


# ============================================================
# CLOSE CONNECTIONS
# ============================================================

oracle_cursor.close()
oracle_conn.close()
sqlite_conn.close()

print("\nMigration completed successfully.")
