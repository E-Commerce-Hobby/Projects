# tests/test_hu013_comprobante_pos.py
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


def test_ca1_ca2_generar_comprobante_y_rechazar_duplicado(client):
    """CA1 & CA2: Genera comprobante único (200) y rechaza segunda generación para misma venta (400)."""
    sale = client.post(
        "/api/v1/pos/sales",
        json={
            "cash_register_id": 1,
            "products": [{"product_code": "7701234567890", "quantity": 1}],
            "payment_method": "efectivo",
        },
    )
    assert sale.status_code == 201
    sale_id = sale.json()["data"]["id"]

    rec1 = client.post(f"/api/v1/pos/sales/{sale_id}/receipt")
    assert rec1.status_code == 200
    assert rec1.json()["receipt_number"].startswith("CMP-")

    rec2 = client.post(f"/api/v1/pos/sales/{sale_id}/receipt")
    assert rec2.status_code in (400, 409)
    assert rec2.json()["success"] is False


def test_ca3_venta_inexistente_retorna_404(client):
    """CA3: Solicitar comprobante de una venta inexistente retorna HTTP 404."""
    resp = client.post("/api/v1/pos/sales/9999/receipt")
    assert resp.status_code == 404
    assert resp.json()["success"] is False
