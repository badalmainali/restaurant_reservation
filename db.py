import sqlite3
import hashlib

DB_PATH = "restaurant_reservations.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Create all tables first
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin', 'staff'))
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        contact TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE,
        gender TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS tables (
        table_id INTEGER PRIMARY KEY AUTOINCREMENT,
        size INTEGER NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS reservations (
        reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        party_size INTEGER NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        table_id INTEGER NOT NULL,
        FOREIGN KEY (table_id) REFERENCES tables(table_id),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS events (
        event_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        max_participants INTEGER NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS event_bookings (
        booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id INTEGER NOT NULL,
        customer_id INTEGER NOT NULL,
        FOREIGN KEY(event_id) REFERENCES events(event_id),
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
        UNIQUE(event_id, customer_id)
    )''')

    # Now run any selects / prepopulates

    c.execute('SELECT COUNT(*) FROM tables')
    if c.fetchone()[0] == 0:
        for size, qty in [(2, 5), (4, 5), (6, 3)]:
            for _ in range(qty):
                c.execute('INSERT INTO tables (size) VALUES (?)', (size,))

    # Create default admin user if not exists
    c.execute('SELECT * FROM users WHERE username = ?', ('admin',))
    if not c.fetchone():
        c.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
            ('admin', hash_password('admin123'), 'admin'))

    conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()
