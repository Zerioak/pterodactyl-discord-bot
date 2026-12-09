"""
credentials_db.py
Secure storage of per-user Pterodactyl Client API keys.

Fernet key resolution order:
1. CREDENTIAL_ENCRYPTION_KEY environment variable (existing deployments).
2. Persistent local key file: data/credential_encryption.key.
3. Generate a new key only when no encrypted credential records exist.

The key file must live on persistent storage for container deployments.
"""

from __future__ import annotations

import logging
import os
import sqlite3
from pathlib import Path
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken

log = logging.getLogger("ptero-bot.credentials")

DATA_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DATA_DIR / "user_credentials.db"
KEY_PATH = DATA_DIR / "credential_encryption.key"


def _database_has_encrypted_credentials() -> bool:
    """Return True if the existing database contains encrypted credentials.

    Do not create the database or table during this check. Database errors are
    allowed to propagate so startup fails safely rather than replacing a key.
    """
    if not DB_PATH.exists():
        return False

    with sqlite3.connect(DB_PATH) as conn:
        table = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='user_credentials'"
        ).fetchone()
        if not table:
            return False
        row = conn.execute(
            "SELECT 1 FROM user_credentials WHERE encrypted_key IS NOT NULL LIMIT 1"
        ).fetchone()
        return row is not None


def _validate_fernet_key(key: str, source: str) -> Fernet:
    try:
        return Fernet(key.encode("utf-8"))
    except (TypeError, ValueError) as exc:
        raise RuntimeError(
            f"The credential encryption key from {source} is invalid. "
            "Restore the original valid Fernet key; existing encrypted credentials "
            "must not be replaced with a new key."
        ) from exc


def _read_key_file() -> str:
    try:
        key = KEY_PATH.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise RuntimeError(
            "Could not read the persistent credential encryption key file. "
            "Check the data directory and file permissions."
        ) from exc
    if not key:
        raise RuntimeError(
            "The persistent credential encryption key file is empty. "
            "Restore the original key; do not generate a replacement."
        )
    return key


def _write_key_file(key: str) -> None:
    """Create the key file exclusively so concurrent starts cannot overwrite it."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(DATA_DIR, 0o700)
    except OSError:
        # Some filesystems/containers do not support chmod; file creation below
        # still uses restrictive permissions where the platform supports them.
        pass

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    try:
        fd = os.open(KEY_PATH, flags, 0o600)
    except FileExistsError:
        # Another process may have created it between our check and write.
        return
    except OSError as exc:
        raise RuntimeError(
            "Could not securely create the credential encryption key file. "
            "Check that the bot's data directory is writable and persistent."
        ) from exc

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(key + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.chmod(KEY_PATH, 0o600)
        except OSError:
            pass
    except OSError as exc:
        try:
            KEY_PATH.unlink(missing_ok=True)
        except OSError:
            pass
        raise RuntimeError(
            "Could not save the credential encryption key securely. "
            "Check filesystem permissions and persistent storage."
        ) from exc


def _load_or_create_fernet() -> Fernet:
    env_key = os.getenv("CREDENTIAL_ENCRYPTION_KEY", "").strip()

    # Backward compatibility: deployments that already set the environment
    # variable continue to use that exact key.
    if env_key:
        fernet = _validate_fernet_key(env_key, "CREDENTIAL_ENCRYPTION_KEY")
        if KEY_PATH.exists():
            stored_key = _read_key_file()
            if stored_key != env_key:
                raise RuntimeError(
                    "CREDENTIAL_ENCRYPTION_KEY does not match the persistent key file. "
                    "Refusing to guess which key protects the database. Restore the "
                    "original key or perform an explicit credential-key migration."
                )
        return fernet

    if KEY_PATH.exists():
        key = _read_key_file()
        return _validate_fernet_key(key, str(KEY_PATH))

    # A database containing encrypted records without its original key cannot
    # be recovered by generating a new key. Stop before making any changes.
    if _database_has_encrypted_credentials():
        raise RuntimeError(
            "Encrypted credentials already exist, but no encryption key was found. "
            "Restore the original CREDENTIAL_ENCRYPTION_KEY or "
            f"{KEY_PATH}. No replacement key was generated and no credentials were changed."
        )

    key = Fernet.generate_key().decode("utf-8")
    _write_key_file(key)

    # Re-read and validate the file, including the concurrent-creation case.
    persisted_key = _read_key_file()
    return _validate_fernet_key(persisted_key, str(KEY_PATH))


def _get_fernet() -> Fernet:
    return _load_or_create_fernet()


def init_db() -> None:
    # Resolve/validate encryption before creating or modifying the database.
    _get_fernet()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(DATA_DIR, 0o700)
    except OSError:
        pass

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
    log.info("Credentials database initialized.")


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
        log.error(
            "Could not decrypt stored credentials for Discord user %s. "
            "Check that the original encryption key is configured.",
            discord_id,
        )
        return None


def get_user_meta(discord_id: int) -> Optional[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT panel_email, panel_username, created_at, updated_at "
            "FROM user_credentials WHERE discord_id = ?",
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
