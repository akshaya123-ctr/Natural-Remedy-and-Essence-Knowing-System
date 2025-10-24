import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager

DB_CONFIG = dict(
    dbname = "natural_remedies",   
    user = "postgres",            
    password = "odoo",    
    host = "localhost",
    port = "5432",
)

def get_connection():
    return psycopg2.connect(cursor_factory=RealDictCursor, **DB_CONFIG)

@contextmanager
def get_cursor(commit=False):
    conn = get_connection()
    try:
        cur = conn.cursor()
        yield cur
        if commit:
            conn.commit()
    finally:
        conn.close()

def init_db():
    """Create tables if they don't exist. Run once at app start or manually."""
    with get_cursor(commit=True) as cur:
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name TEXT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT
        );

        CREATE TABLE IF NOT EXISTS experts (
            id SERIAL PRIMARY KEY,
            name TEXT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT,
            is_verified BOOLEAN DEFAULT FALSE,
            is_approved BOOLEAN DEFAULT FALSE
        );

        CREATE TABLE IF NOT EXISTS remedies (
            id SERIAL PRIMARY KEY,
            expert_id INTEGER REFERENCES experts(id) ON DELETE SET NULL,
            category TEXT,
            name TEXT,
            description TEXT,
            ingredients TEXT,
            benefits TEXT,
            preparation TEXT,
            how_to_use TEXT,
            how_to_grow TEXT,
            status TEXT DEFAULT 'pending'
        );

        CREATE TABLE IF NOT EXISTS feedback (
            id SERIAL PRIMARY KEY,
            username TEXT,
            feedback TEXT,
            date TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS user_favorites (
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            remedy_id INTEGER REFERENCES remedies(id) ON DELETE CASCADE,
            PRIMARY KEY(user_id, remedy_id)
        );
        """)

if __name__ == '__main__':
    print('Initializing DB (creating tables if needed)...')
    init_db()
    print('Done. Edit DB_CONFIG in data_base.py to match your DB credentials.')
