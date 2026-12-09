"""
credentials_db.py
Secure storage of per-user Pterodactyl Client API keys.
Keys are encrypted at rest with Fernet (CREDENTIAL_ENCRYPTION_KEY).
"""

from __future__ import annotations

import os
import sqlite3
import logging
from typing import Optional
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

log = logging.getLogger("ptero-bot.credentials")

DB_PATH = Path(__file__).resolve().parent / "data" / "user_credentials.db"


def _get_fernet() -> Fernet:
    key = os.getenv("CREDENTIAL_ENCRYPTION_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "CREDENTIAL_ENCRYPTION_KEY is not set. "
            "Generate one with: python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
        )
    try:
        return Fernet(key.encode() if isinstance(key, str) else key)
    except Exception as e:
        raise RuntimeError(f"Invalid CREDENTIAL_ENCRYPTION_KEY: {e}") from e


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS user_credentials (
                discord_id   INTEGER PRIMARY KEY,
                encrypted_key TEXT NOT NULL,
                panel_email  TEXT,
                panel_username TEXT,
                created_at   TEXT DEFAULT (datetime('now')),
                updated_at   TEXT DEFAULT (datetime('now'))
            )
            """
        )
        conn.commit()
    log.info("Credentials database ready at %s", DB_PATH)


def save_credentials(
    discord_id: int,
    api_key: str,
    panel_email: Optional[str] = None,
    panel_username: Optional[str] = None,
) -> None:
    f = _get_fernet()
    token = f.encrypt(api_key.encode("utf-8")).decode("utf-8")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO user_credentials (discord_id, encrypted_key, panel_email, panel_username, updated_at)
            VALUES (?, ?, ?, ?, datetime('now'))
            ON CONFLICT(discord_id) DO UPDATE SET
                encrypted_key = excluded.encrypted_key,
                panel_email = excluded.panel_email,
                panel_username = excluded.panel_username,
                updated_at = datetime('now')
            """,
            (discord_id, token, panel_email, panel_username),
        )
        conn.commit()
    log.info("Saved encrypted credentials for Discord user %s", discord_id)


def get_api_key(discord_id: int) -> Optional[str]:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT encrypted_key FROM user_credentials WHERE discord_id = ?",
            (discord_id,),
        ).fetchone()
    if not row:
        return None
    f = _get_fernet()
    try:
        return f.decrypt(row[0].encode("utf-8")).decode("utf-8")
    except InvalidToken:
        log.error("Failed to decrypt credentials for Discord user %s (wrong key?)", discord_id)
        return None


def get_user_meta(discord_id: int) -> Optional[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT panel_email, panel_username, created_at, updated_at FROM user_credentials WHERE discord_id = ?",
            (discord_id,),
        ).fetchone()
    if not row:
        return None
    return {
        "panel_email": row[0],
        "panel_username": row[1],
        "created_at": row[2],
        "updated_at": row[3],
    }


def delete_credentials(discord_id: int) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "DELETE FROM user_credentials WHERE discord_id = ?",
            (discord_id,),
        )
        conn.commit()
        return cur.rowcount > 0


def has_credentials(discord_id: int) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT 1 FROM user_credentials WHERE discord_id = ?",
            (discord_id,),
        ).fetchone()
    return row is not None
