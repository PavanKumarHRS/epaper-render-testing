import oracledb

connection = oracledb.connect(
    user="ADMIN",
    password="#Rpcloud2026",
    dsn="""(description=
    (retry_count=20)(retry_delay=3)
    (address=(protocol=tcps)(port=1522)
    (host=adb.ap-mumbai-1.oraclecloud.com))
    (connect_data=(service_name=g6977ac09b395b1_epaperdb_medium.adb.oraclecloud.com))
    (security=(ssl_server_dn_match=yes))
    )"""
)

cursor = connection.cursor()

cursor.execute("""
    SELECT table_name
    FROM user_tables
    WHERE table_name = 'PRODUCTS'
""")

print("Table:", cursor.fetchone())

cursor.close()
connection.close()
