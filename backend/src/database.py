import hashlib
import hmac
import os
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("POKECATALOG_DB_PATH", "/tmp/pokecatalog.sqlite3" if os.getenv("VERCEL") else str(BASE_DIR / "db" / "pokecatalog.sqlite3")))
SCHEMA_PATH = BASE_DIR / "db" / "schema.sql"


def get_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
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


def migrate_remove_jogo(connection):
    equipe_exists = connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='equipe'").fetchone()
    columns = {row["name"] for row in connection.execute("PRAGMA table_info(equipe)").fetchall()} if equipe_exists else set()
    if "jogo_id" not in columns:
        connection.execute("DROP TABLE IF EXISTS jogo")
        connection.commit()
        return

    jogo_exists = connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='jogo'").fetchone()
    game_map = {row["id"]: row["slug"] for row in connection.execute("SELECT id, slug FROM jogo").fetchall()} if jogo_exists else {}
    teams = connection.execute("SELECT id, usuario_id, jogo_id, nome, criado_em, atualizado_em FROM equipe").fetchall()
    pokemon_exists = connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='equipe_pokemon'").fetchone()
    pokemon_rows = connection.execute("SELECT equipe_id, posicao, pokemon_api_id, nome, imagem, tipos, adicionado_em FROM equipe_pokemon").fetchall() if pokemon_exists else []

    connection.execute("PRAGMA foreign_keys = OFF")
    connection.execute("DROP TABLE IF EXISTS equipe_pokemon_ataque")
    connection.execute("DROP TABLE IF EXISTS equipe_pokemon")
    connection.execute("DROP TABLE IF EXISTS equipe")
    connection.execute("""
        CREATE TABLE equipe (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
            jogo_slug TEXT NOT NULL DEFAULT 'firered',
            nome TEXT NOT NULL DEFAULT 'Meu Time',
            criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    for team in teams:
        connection.execute(
            "INSERT INTO equipe (id, usuario_id, jogo_slug, nome, criado_em, atualizado_em) VALUES (?, ?, ?, ?, ?, ?)",
            (team["id"], team["usuario_id"], game_map.get(team["jogo_id"], "firered"), team["nome"], team["criado_em"], team["atualizado_em"]),
        )

    connection.execute("""
        CREATE TABLE equipe_pokemon (
            equipe_id INTEGER NOT NULL REFERENCES equipe(id) ON DELETE CASCADE,
            posicao INTEGER NOT NULL CHECK (posicao BETWEEN 1 AND 6),
            pokemon_api_id INTEGER NOT NULL CHECK (pokemon_api_id > 0),
            nome TEXT,
            imagem TEXT,
            tipos TEXT NOT NULL DEFAULT '[]',
            adicionado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (equipe_id, posicao)
        )
    """)
    for item in pokemon_rows:
        connection.execute(
            "INSERT INTO equipe_pokemon (equipe_id, posicao, pokemon_api_id, nome, imagem, tipos, adicionado_em) VALUES (?, ?, ?, ?, ?, ?, ?)",
            tuple(item),
        )

    connection.execute("""
        CREATE TABLE IF NOT EXISTS equipe_pokemon_ataque (
            equipe_id INTEGER NOT NULL,
            posicao INTEGER NOT NULL,
            slot INTEGER NOT NULL CHECK (slot BETWEEN 1 AND 4),
            ataque_api_id INTEGER NOT NULL CHECK (ataque_api_id > 0),
            PRIMARY KEY (equipe_id, posicao, slot),
            UNIQUE (equipe_id, posicao, ataque_api_id),
            FOREIGN KEY (equipe_id, posicao)
                REFERENCES equipe_pokemon(equipe_id, posicao)
                ON DELETE CASCADE
        )
    """)
    connection.execute("DROP TABLE IF EXISTS jogo")
    connection.execute("CREATE INDEX IF NOT EXISTS ix_equipe_usuario ON equipe(usuario_id)")
    connection.execute("PRAGMA foreign_keys = ON")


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
        migrate_remove_jogo(connection)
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
