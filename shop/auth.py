"""Accounts and logging in."""
import hashlib
import hmac
import os
import secrets
import sqlite3
import time

from shop.config import SESSION_SECONDS


class NotLoggedIn(Exception):
    """The visitor must log in first."""


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def create_account(db: sqlite3.Connection, email: str, password: str) -> int:
    """Create a customer and return their id."""
    salt = os.urandom(16)
    with db:
        return db.execute(
            "INSERT INTO customers (email, salt, password_hash) VALUES (?, ?, ?)",
            (email.lower(), salt, _hash(password, salt)),
        ).lastrowid


def log_in(db: sqlite3.Connection, email: str, password: str) -> str:
    """Check the password and return a session token."""
    row = db.execute("SELECT * FROM customers WHERE email = ?", (email.lower(),)).fetchone()
    if row is None or not hmac.compare_digest(row["password_hash"], _hash(password, row["salt"])):
        raise NotLoggedIn("Wrong email or password")
    token = secrets.token_urlsafe(32)
    with db:
        db.execute(
            "INSERT INTO sessions (token, customer_id, expires_at) VALUES (?, ?, ?)",
            (token, row["id"], time.time() + SESSION_SECONDS),
        )
    return token


def current_customer(db: sqlite3.Connection, token: str) -> int:
    """Return the id of the logged-in customer."""
    row = db.execute(
        "SELECT customer_id FROM sessions WHERE token = ? AND expires_at > ?", (token, time.time())
    ).fetchone()
    if row is None:
        raise NotLoggedIn("Please log in")
    return row["customer_id"]
