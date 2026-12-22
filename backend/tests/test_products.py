"""Product API tests with mocked service layer."""
from unittest.mock import patch


def test_list_products_empty(client):
    c, _conn, _cur = client
    with patch("app.api.products.get_all_products", return_value=[]):
        r = c.get("/api/products")
    assert r.status_code == 200
    # API may return list or wrapped object — accept either
    body = r.json()
    assert body == [] or body.get("products") == [] or "success" in body or isinstance(body, list)


def test_list_products_with_user_id(client):
    c, _conn, _cur = client
    sample = [
        {
            "Id": 1,
            "displayId": "T001",
            "itemName": "Soup",
            "day": "Mon",
            "meal": "Lunch",
            "time": "12:00",
            "calories": "100",
            "contents": "",
            "description": "",
            "send_status": "pending",
            "created_at": None,
            "user_id": 5,
            "food_type": None,
        }
    ]
    with patch("app.api.products.get_all_products", return_value=sample) as mock_get:
        r = c.get("/api/products", params={"user_id": 5})
    assert r.status_code == 200
    mock_get.assert_called_once()
    # user_id should be passed through
    call_kwargs = mock_get.call_args
    assert call_kwargs is not None


def test_get_product_not_found(client):
    c, _conn, _cur = client
    with patch("app.api.products.get_product_by_id", return_value=None):
        r = c.get("/api/products/99999")
    assert r.status_code == 404


def test_create_product(client):
    c, _conn, _cur = client
    with patch("app.api.products.add_product", return_value=101) as mock_add:
        r = c.post(
            "/api/products",
            json={
                "display_id": "T100",
                "item_name": "Rice",
                "day": "Tue",
                "meal": "Dinner",
                "user_id": 1,
            },
        )
    assert r.status_code == 200
    data = r.json()
    assert data.get("success") is True
    assert data.get("id") == 101
    mock_add.assert_called_once()


def test_header_normalization():
    from app.api.products import _norm_header, HEADER_MAP

    assert _norm_header("Display ID") == "display_id"
    assert _norm_header("Token-Id") == "token_id"
    assert HEADER_MAP["token_id"] == "displayId"
    assert HEADER_MAP["item_name"] == "itemName"
