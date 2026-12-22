"""
Shared fixtures. DB is mocked so CI does not need MySQL.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def mock_db_connection():
    """Fake mysql connection + cursor used by auth / products / gateway."""
    conn = MagicMock()
    cur = MagicMock()
    cur.fetchone.return_value = None
    cur.fetchall.return_value = []
    cur.lastrowid = 1
    conn.cursor.return_value = cur
    return conn, cur


@pytest.fixture
def client(mock_db_connection):
    """
    FastAPI TestClient with DB and startup side-effects patched out.

    Auth does `from app.services.database import get_connection`, so we must
    patch both the source module and the auth module's bound name.
    """
    conn, cur = mock_db_connection

    patches = [
        patch("app.services.database.get_connection", return_value=conn),
        patch("app.api.auth.get_connection", return_value=conn),
        patch("app.services.database.ensure_food_type_column"),
        patch("app.api.popups.ensure_all_popup_tables"),
        patch("app.api.gateway.ensure_gateway_table"),
        patch("app.api.gateway.get_connection", return_value=conn),
        patch("app.services.ble_sender.cleanup_old_payloads"),
    ]
    for p in patches:
        p.start()
    try:
        from app.main import app
        with TestClient(app) as c:
            yield c, conn, cur
    finally:
        for p in patches:
            p.stop()
