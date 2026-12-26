"""User accounts and per-user dataset storage (SQLite).

* Passwords are never stored: only a salted PBKDF2-SHA256 hash (200,000 iterations).
* Every dataset row carries the owner's user_id, and every query filters on it,
  so one user can never read or delete another user's data.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

DB_PATH = Path(os.getenv("DATAPULSE_DB", Path(__file__).resolve().parent.parent / "data" / "datapulse.db"))
PBKDF2_ITERATIONS = 200_000
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")
MAX_DATASETS_PER_USER = 50

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    full_name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_login TEXT
);
CREATE TABLE IF NOT EXISTS datasets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    filename TEXT NOT NULL,
    content BLOB NOT NULL,
    sha256 TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL,
    UNIQUE(user_id, sha256)
);
CREATE INDEX IF NOT EXISTS idx_datasets_user ON datasets(user_id);
"""


@contextmanager
def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db() -> None:
    with _connect() as con:
        con.executescript(SCHEMA)


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------------- passwords
def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ITERATIONS)
    return digest.hex(), salt


def verify_password(password: str, password_hash: str, salt: str) -> bool:
    candidate, _ = hash_password(password, salt)
    return hmac.compare_digest(candidate, password_hash)


# ---------------------------------------------------------------- users
def validate_signup(username: str, full_name: str, password: str, confirm: str) -> str | None:
    """Return an error message, or None if the details are acceptable."""
    if not USERNAME_RE.match(username or ""):
        return "Username must be 3–30 characters: letters, numbers, dot, dash or underscore."
    if not (full_name or "").strip():
        return "Please enter your name."
    if len(password or "") < 6:
        return "Password must be at least 6 characters."
    if password != confirm:
        return "The two passwords do not match."
    return None


def create_user(username: str, full_name: str, password: str) -> tuple[bool, str]:
    pw_hash, salt = hash_password(password)
    try:
        with _connect() as con:
            con.execute(
                "INSERT INTO users(username, full_name, password_hash, salt, created_at) VALUES (?,?,?,?,?)",
                (username.strip(), full_name.strip(), pw_hash, salt, _now()),
            )
        return True, "Account created."
    except sqlite3.IntegrityError:
        return False, "That username is already taken. Please choose another one."


def authenticate(username: str, password: str) -> dict | None:
    with _connect() as con:
        row = con.execute("SELECT * FROM users WHERE username = ?", ((username or "").strip(),)).fetchone()
        if row is None:
            # Spend the same time as a real check so usernames cannot be probed by timing.
            hash_password(password or "")
            return None
        if not verify_password(password or "", row["password_hash"], row["salt"]):
            return None
        con.execute("UPDATE users SET last_login = ? WHERE id = ?", (_now(), row["id"]))
        return {"id": row["id"], "username": row["username"], "full_name": row["full_name"],
                "created_at": row["created_at"]}


# ---------------------------------------------------------------- datasets (always scoped to one user)
def save_dataset(user_id: int, filename: str, content: bytes) -> int:
    """Store an uploaded file for this user; re-uploading the same file just refreshes it."""
    sha = hashlib.sha256(content).hexdigest()
    with _connect() as con:
        existing = con.execute("SELECT id FROM datasets WHERE user_id = ? AND sha256 = ?", (user_id, sha)).fetchone()
        if existing:
            con.execute("UPDATE datasets SET uploaded_at = ?, filename = ? WHERE id = ?", (_now(), filename, existing["id"]))
            return existing["id"]
        count = con.execute("SELECT COUNT(*) FROM datasets WHERE user_id = ?", (user_id,)).fetchone()[0]
        if count >= MAX_DATASETS_PER_USER:  # drop the oldest to stay within the limit
            con.execute("DELETE FROM datasets WHERE id = (SELECT id FROM datasets WHERE user_id = ? "
                        "ORDER BY uploaded_at ASC LIMIT 1)", (user_id,))
        cur = con.execute(
            "INSERT INTO datasets(user_id, filename, content, sha256, size_bytes, uploaded_at) VALUES (?,?,?,?,?,?)",
            (user_id, filename, content, sha, len(content), _now()),
        )
        return cur.lastrowid


def list_datasets(user_id: int) -> list[dict]:
    with _connect() as con:
        rows = con.execute(
            "SELECT id, filename, size_bytes, uploaded_at FROM datasets WHERE user_id = ? ORDER BY uploaded_at DESC",
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_dataset(user_id: int, dataset_id: int) -> dict | None:
    with _connect() as con:
        row = con.execute("SELECT id, filename, content, uploaded_at FROM datasets WHERE id = ? AND user_id = ?",
                          (dataset_id, user_id)).fetchone()
    return dict(row) if row else None


def latest_dataset(user_id: int) -> dict | None:
    items = list_datasets(user_id)
    return get_dataset(user_id, items[0]["id"]) if items else None


def delete_dataset(user_id: int, dataset_id: int) -> bool:
    with _connect() as con:
        return con.execute("DELETE FROM datasets WHERE id = ? AND user_id = ?", (dataset_id, user_id)).rowcount > 0


def delete_all_datasets(user_id: int) -> int:
    with _connect() as con:
        return con.execute("DELETE FROM datasets WHERE user_id = ?", (user_id,)).rowcount
