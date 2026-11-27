"""Shared intentionally insecure lab configuration and persistence helpers."""
import os
import sqlite3
from pathlib import Path

from fastapi import HTTPException

JWT_SECRET = "nyanify-super-secret-please-change-me"  # Intentionally committed.
DATABASE = Path(__file__).parent / "nyanify.db"
UPLOADS = Path(__file__).parent / "uploads"


def lab_enabled() -> None:
    if os.getenv("NYANIFY_LAB") != "true":
        raise HTTPException(403, "This intentionally vulnerable lab requires NYANIFY_LAB=true")


def connection() -> sqlite3.Connection:
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def seed_database() -> None:
    """Create predictable dummy data. Never use these values outside the lab."""
    lab_enabled()
    UPLOADS.mkdir(exist_ok=True)
    with connection() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, email TEXT);
        CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price REAL, internal_cost REAL);
        CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER, address TEXT, card_last4 TEXT);
        """)
        if not db.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            db.executemany("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", [("alice", "alice-password", "alice@nyanify.test"), ("bob", "bob-password", "bob@nyanify.test"), ("admin", "admin-password", "admin@nyanify.test")])
        if not db.execute("SELECT 1 FROM products LIMIT 1").fetchone():
            db.executemany("INSERT INTO products (name, price, internal_cost) VALUES (?, ?, ?)", [("Cat keyboard", 49.99, 12.00), ("Laser pointer", 9.99, 1.50), ("Nyan hoodie", 29.99, 8.00)])
        if not db.execute("SELECT 1 FROM orders LIMIT 1").fetchone():
            db.executemany("INSERT INTO orders (user_id, product_id, address, card_last4) VALUES (?, ?, ?, ?)", [(1, 1, "1 Purr Lane", "4242"), (2, 2, "2 Meow Street", "1111")])
