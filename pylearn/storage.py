"""Users and progress, stored as JSON files under ``data/``.

Passwords are hashed with PBKDF2-HMAC-SHA256 and a random salt per user.
Accounts created by older versions (plain, unsalted SHA-256) still log in, and
their hash is upgraded to the salted format the first time they do.
"""
from __future__ import annotations

import datetime
import hashlib
import hmac
import json
import os
from pathlib import Path

DATA_DIR = Path(os.environ.get("PYLEARN_DATA_DIR", "data"))
PBKDF2_ROUNDS = 200_000


def _users_file() -> Path:
    return DATA_DIR / "users.json"


def _progress_file() -> Path:
    return DATA_DIR / "progress.json"


def _load(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(path)          # atomic: a crash never leaves a half-written file


def load_users() -> dict:
    return _load(_users_file())


def save_users(users: dict) -> None:
    _save(_users_file(), users)


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ROUNDS)
    return f"pbkdf2${PBKDF2_ROUNDS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    if stored.startswith("pbkdf2$"):
        _, rounds, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(rounds))
        return hmac.compare_digest(digest.hex(), digest_hex)
    legacy = hashlib.sha256(password.encode()).hexdigest()       # accounts from older versions
    return hmac.compare_digest(legacy, stored)


def create_user(username: str, password: str) -> str | None:
    """Create an account. Returns an error message, or None on success."""
    users = load_users()
    if username in users:
        return "Username already taken."
    if len(username) < 3:
        return "Username must be at least 3 characters."
    if len(password) < 6:
        return "Password must be at least 6 characters."
    users[username] = {"password": hash_password(password), "profile": {},
                       "created": datetime.datetime.now().isoformat(timespec="seconds")}
    save_users(users)
    return None


def authenticate(username: str, password: str) -> dict | None:
    """Return the user's record if the password is right, else None."""
    users = load_users()
    user = users.get(username)
    if not user or not verify_password(password, user["password"]):
        return None
    if not user["password"].startswith("pbkdf2$"):
        user["password"] = hash_password(password)      # upgrade the legacy hash
        save_users(users)
    return user


def save_profile(username: str, profile: dict) -> None:
    users = load_users()
    if username in users:
        users[username]["profile"] = profile
        save_users(users)


def load_progress() -> dict:
    return _load(_progress_file())


def get_user_progress(username: str) -> dict:
    return load_progress().get(username, {})


def mark_module(username: str, module_id: str, understood: bool) -> None:
    progress = load_progress()
    progress.setdefault(username, {})[module_id] = {
        "understood": understood,
        "completed_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    _save(_progress_file(), progress)
