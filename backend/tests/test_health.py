"""Smoke tests — no DB required beyond mocks in conftest."""


def test_health_ok(client):
    c, _conn, _cur = client
    r = c.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_openapi_available(client):
    c, _conn, _cur = client
    r = c.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    assert body["info"]["title"] == "E-Paper Manager API"
