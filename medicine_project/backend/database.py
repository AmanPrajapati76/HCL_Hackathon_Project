import sqlite3

def get_connection():
    conn = sqlite3.connect("medicine.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        category TEXT,
        supplier TEXT,
        quantity INTEGER,
        price REAL,
        expiry_date TEXT,
        reorder_level INTEGER
    )
    """)

    conn.commit()
    conn.close()