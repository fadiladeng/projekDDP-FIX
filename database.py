import hashlib
import hmac
import os
import sqlite3

DB_NAME = "sampah.db"


def _get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def _hash_password(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000).hex()


def init_db():
    with _get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'petugas'
            )
            """
        )


def add_user(username: str, password: str, role: str = "petugas") -> bool:
    salt = os.urandom(16)
    try:
        with _get_conn() as conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, salt, role) VALUES (?, ?, ?, ?)",
                (username, _hash_password(password, salt), salt.hex(), role),
            )
        return True
    except sqlite3.IntegrityError:  # username sudah ada
        return False


def authenticate_user(username: str, password: str):
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
    if row is None:
        return None
    hash_input = _hash_password(password, bytes.fromhex(row["salt"]))
    if hmac.compare_digest(hash_input, row["password_hash"]):
        return {"username": row["username"], "role": row["role"]}
    return None
