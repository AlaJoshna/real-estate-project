import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Joshna@7989",
        database="realestate",
        autocommit=False,
        ssl_disabled=True
    )
    print("Success")
    conn.close()
except Exception as e:
    print(f"Error: {e}")
