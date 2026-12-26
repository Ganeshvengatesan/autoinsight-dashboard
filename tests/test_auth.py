"""Tests for accounts, password hashing and per-user data separation."""
import importlib
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture()
def auth(monkeypatch):
    monkeypatch.setenv("DATAPULSE_DB", str(Path(tempfile.mkdtemp()) / "test.db"))
    import src.auth as module
    module = importlib.reload(module)
    module.init_db()
    return module


def test_password_is_hashed_and_verified(auth):
    h, salt = auth.hash_password("secret123")
    assert h != "secret123" and len(h) == 64
    assert auth.verify_password("secret123", h, salt)
    assert not auth.verify_password("wrong", h, salt)


def test_signup_validation(auth):
    assert auth.validate_signup("ab", "Name", "secret1", "secret1")           # username too short
    assert auth.validate_signup("good_user", "", "secret1", "secret1")       # missing name
    assert auth.validate_signup("good_user", "Name", "123", "123")           # password too short
    assert auth.validate_signup("good_user", "Name", "secret1", "secret2")   # mismatch
    assert auth.validate_signup("good_user", "Name", "secret1", "secret1") is None


def test_create_and_login(auth):
    assert auth.create_user("alice", "Alice A", "pass1234")[0]
    assert not auth.create_user("ALICE", "Other", "pass1234")[0]             # usernames are case-insensitive
    assert auth.authenticate("alice", "pass1234")["full_name"] == "Alice A"
    assert auth.authenticate("alice", "nope") is None
    assert auth.authenticate("nobody", "pass1234") is None


def test_users_only_see_their_own_datasets(auth):
    auth.create_user("alice", "Alice", "pass1234")
    auth.create_user("bob", "Bob", "pass1234")
    a = auth.authenticate("alice", "pass1234")["id"]
    b = auth.authenticate("bob", "pass1234")["id"]
    ds_a = auth.save_dataset(a, "alice.csv", b"x,y\n1,2\n")
    auth.save_dataset(b, "bob.csv", b"p,q\n3,4\n")

    assert [d["filename"] for d in auth.list_datasets(a)] == ["alice.csv"]
    assert [d["filename"] for d in auth.list_datasets(b)] == ["bob.csv"]
    assert auth.get_dataset(b, ds_a) is None            # Bob cannot open Alice's file
    assert not auth.delete_dataset(b, ds_a)             # ...or delete it
    assert auth.get_dataset(a, ds_a)["content"] == b"x,y\n1,2\n"


def test_reupload_same_file_is_not_duplicated(auth):
    auth.create_user("alice", "Alice", "pass1234")
    a = auth.authenticate("alice", "pass1234")["id"]
    first = auth.save_dataset(a, "data.csv", b"a,b\n1,2\n")
    second = auth.save_dataset(a, "data_copy.csv", b"a,b\n1,2\n")
    assert first == second and len(auth.list_datasets(a)) == 1


def test_delete_all_my_data(auth):
    auth.create_user("alice", "Alice", "pass1234")
    auth.create_user("bob", "Bob", "pass1234")
    a = auth.authenticate("alice", "pass1234")["id"]
    b = auth.authenticate("bob", "pass1234")["id"]
    auth.save_dataset(a, "1.csv", b"a\n1\n")
    auth.save_dataset(a, "2.csv", b"a\n2\n")
    auth.save_dataset(b, "b.csv", b"a\n3\n")
    assert auth.delete_all_datasets(a) == 2
    assert auth.list_datasets(a) == [] and len(auth.list_datasets(b)) == 1   # Bob's data untouched
