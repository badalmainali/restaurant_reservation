import sqlite3

db_path = "restaurant_reservations.db"

with sqlite3.connect(db_path) as conn:
    c = conn.cursor()
    try:
        c.execute("ALTER TABLE customers ADD COLUMN username TEXT UNIQUE")
    except Exception as e:
        print("username:", e)
    try:
        c.execute("ALTER TABLE customers ADD COLUMN name TEXT")
    except Exception as e:
        print("name:", e)
    try:
        c.execute("ALTER TABLE customers ADD COLUMN email TEXT UNIQUE")
    except Exception as e:
        print("email:", e)
    try:
        c.execute("ALTER TABLE customers ADD COLUMN gender TEXT")
    except Exception as e:
        print("gender:", e)
    conn.commit()
print("DONE!")
