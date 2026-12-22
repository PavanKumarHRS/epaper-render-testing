"""Auth unit + API tests with mocked DB."""
from unittest.mock import patch

from app.api.auth import hash_password, verify_password


def test_hash_and_verify_password():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed) is True
    assert verify_password("wrong", hashed) is False


def test_register_requires_fields(client):
    c, _conn, _cur = client
    r = c.post("/api/auth/register", json={"username": "", "password": ""})
    assert r.status_code == 400


def test_register_success(client):
    c, conn, cur = client
    cur.fetchone.return_value = None  # username free
    r = c.post(
        "/api/auth/register",
        json={"username": "alice", "password": "pass1234"},
    )
    assert r.status_code == 200
    assert r.json()["success"] is True
    conn.commit.assert_called()


def test_register_duplicate_username(client):
    c, _conn, cur = client
    cur.fetchone.return_value = {"id": 1}
    r = c.post(
        "/api/auth/register",
        json={"username": "alice", "password": "pass1234"},
    )
    assert r.status_code == 400
    assert "already exists" in r.json()["detail"].lower()


def test_login_invalid_user(client):
    c, _conn, cur = client
    cur.fetchone.return_value = None
    r = c.post(
        "/api/auth/login",
        json={"username": "nobody", "password": "x"},
    )
    assert r.status_code == 401


def test_login_success(client):
    c, _conn, cur = client
    hashed = hash_password("pass1234")
    cur.fetchone.return_value = {
        "id": 42,
        "username": "alice",
        "password_hash": hashed,
    }
    r = c.post(
        "/api/auth/login",
        json={"username": "alice", "password": "pass1234"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    assert data["user"]["id"] == 42
    assert data["user"]["username"] == "alice"
