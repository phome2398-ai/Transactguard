import sqlite3
import os
from flask import g, current_app
from backend.config import Config

def get_db(db_path=None):
    """Get a database connection with dict-like row access and FK constraints enabled."""
    if db_path is None:
        if current_app:
            db_path = current_app.config.get('DATABASE_PATH', Config.DATABASE_PATH)
        else:
            db_path = Config.DATABASE_PATH

    # If within a Flask application context, cache in `g`
    if current_app:
        if 'db' not in g:
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            g.db = conn
        return g.db
    else:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

def close_db(e=None):
    """Close the database connection at the end of the Flask request."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db(schema_path=None, db_path=None):
    """Initialize database tables using the schema.sql file."""
    if schema_path is None:
        schema_path = os.path.join(Config.BASE_DIR, 'database', 'schema.sql')
    if db_path is None:
        if current_app:
            db_path = current_app.config.get('DATABASE_PATH', Config.DATABASE_PATH)
        else:
            db_path = Config.DATABASE_PATH

    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()

def query_all(query, args=(), db_path=None):
    """Execute a SELECT query and return a list of dictionaries."""
    conn = get_db(db_path)
    cur = conn.cursor()
    cur.execute(query, args)
    rows = cur.fetchall()
    result = [dict(row) for row in rows]
    cur.close()
    if not current_app:
        conn.close()
    return result

def query_one(query, args=(), db_path=None):
    """Execute a SELECT query and return a single dictionary or None."""
    conn = get_db(db_path)
    cur = conn.cursor()
    cur.execute(query, args)
    row = cur.fetchone()
    result = dict(row) if row else None
    cur.close()
    if not current_app:
        conn.close()
    return result

def execute(query, args=(), db_path=None):
    """Execute an INSERT, UPDATE, or DELETE query with parameterized inputs."""
    conn = get_db(db_path)
    cur = conn.cursor()
    cur.execute(query, args)
    conn.commit()
    last_id = cur.lastrowid
    cur.close()
    if not current_app:
        conn.close()
    return last_id
