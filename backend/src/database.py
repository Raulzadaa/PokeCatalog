import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "db" / "pokecatalog.sqlite3"
SCHEMA_PATH = BASE_DIR / "db" / "schema.sql"


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, salt, expected = stored.split("$", 2)
        if algorithm != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000).hex()
        return hmac.compare_digest(candidate, expected)
    except (ValueError, AttributeError):
        return False


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = get_db()
    try:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        existing = connection.execute(
            "SELECT id FROM usuario WHERE nome_usuario = ?", ("raul",)
        ).fetchone()
        if not existing:
            connection.execute(
                "INSERT INTO usuario (nome_usuario, email, senha_hash) VALUES (?, ?, ?)",
                ("raul", "raul@pokecatalog.com", hash_password("zada")),
            )
        connection.commit()
    finally:
        connection.close()


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    expires = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
    connection = get_db()
    try:
        connection.execute("DELETE FROM sessao WHERE expira_em < ?", (datetime.now(timezone.utc).isoformat(),))
        connection.execute(
            "INSERT INTO sessao (token_hash, usuario_id, expira_em) VALUES (?, ?, ?)",
            (token_hash, user_id, expires),
        )
        connection.commit()
    finally:
        connection.close()
    return token


def get_user_by_session(token: str | None):
    if not token:
        return None
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    connection = get_db()
    try:
        user = connection.execute(
            """
            SELECT u.* FROM sessao s
            JOIN usuario u ON u.id = s.usuario_id
            WHERE s.token_hash = ? AND s.expira_em > ?
            """,
            (token_hash, datetime.now(timezone.utc).isoformat()),
        ).fetchone()
        return dict(user) if user else None
    finally:
        connection.close()


def delete_session(token: str | None):
    if not token:
        return
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    connection = get_db()
    try:
        connection.execute("DELETE FROM sessao WHERE token_hash = ?", (token_hash,))
        connection.commit()
    finally:
        connection.close()
