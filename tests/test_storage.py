import hashlib
import importlib

import pytest


@pytest.fixture
def storage(tmp_path, monkeypatch):
    monkeypatch.setenv("PYLEARN_DATA_DIR", str(tmp_path))
    import pylearn.storage as s
    return importlib.reload(s)


def test_create_and_authenticate(storage):
    assert storage.create_user("ana", "secret1") is None
    assert storage.create_user("ana", "secret1") == "Username already taken."
    assert storage.authenticate("ana", "secret1") is not None
    assert storage.authenticate("ana", "wrong") is None


def test_passwords_are_salted(storage):
    storage.create_user("ana", "secret1")
    storage.create_user("bob", "secret1")
    users = storage.load_users()
    assert users["ana"]["password"] != users["bob"]["password"]
    assert users["ana"]["password"].startswith("pbkdf2$")


def test_legacy_hash_still_logs_in_and_is_upgraded(storage):
    storage.save_users({"old": {"password": hashlib.sha256(b"secret1").hexdigest(), "profile": {}}})
    assert storage.authenticate("old", "secret1") is not None
    assert storage.load_users()["old"]["password"].startswith("pbkdf2$")


def test_progress(storage):
    storage.mark_module("ana", "M01", True)
    assert storage.get_user_progress("ana")["M01"]["understood"] is True
