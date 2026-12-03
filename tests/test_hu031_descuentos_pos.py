# tests/test_hu031_descuentos_pos.py
import pytest
from fastapi.testclient import TestClient

from app.api.pos import get_pos_repository
from app.repositories.pos_repository import PosRepository
from main import app


@pytest.fixture
def client():
    repo = PosRepository()
    app.dependency_overrides[get_pos_repository] = lambda: repo
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.pop(get_pos_repository, None)


def test_ca2_descuento_inexistente_retorna_404(client):
    """CA2: Descuento inexistente rechaza con HTTP 404 sin alterar la venta."""
    sale = client.post(
        "/api/v1/pos/sales",
        json={
            "cash_register_id": 1,
            "products": [{"product_code": "7701234567890", "quantity": 2}],
            "payment_method": "efectivo",
        },
    )
    assert sale.status_code == 201
    sale_id = sale.json()["data"]["id"]

    resp = client.post(
        f"/api/v1/pos/sales/{sale_id}/discounts",
        json={"discount_id": "DESC-NO-EXISTE"},
    )
    assert resp.status_code == 404
    assert resp.json()["success"] is False


def test_venta_inexistente_o_payload_vacio(client):
    """DoD: Payload vacío retorna 400 y venta inexistente retorna 404."""
    assert client.post("/api/v1/pos/sales/1/discounts", json={}).status_code == 400
    resp_404 = client.post(
        "/api/v1/pos/sales/9999/discounts",
        json={"discount_id": "DESC10"},
    )
    assert resp_404.status_code == 404
