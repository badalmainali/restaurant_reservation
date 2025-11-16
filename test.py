import sqlite3
with sqlite3.connect("restaurant_reservations.db") as conn:
    c = conn.cursor()
    c.execute("PRAGMA table_info(customers)")
    for row in c.fetchall():
        print(row)
