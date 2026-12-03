# tests/test_hu012_ventas_pos.py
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


def test_ca1_y_ca2_busqueda_producto_por_codigo_barras(client):
    """CA1 & CA2: Búsqueda exitosa (200) y código inexistente (404)."""
    ok = client.get("/api/v1/pos/products/search", params={"barcode": "7701234567890"})
    assert ok.status_code == 200

    not_found = client.get("/api/v1/pos/products/search", params={"barcode": "0000000000"})
    assert not_found.status_code == 404


def test_ca3_registrar_venta_pos_en_caja_abierta_201(client):
    """CA3: Registra venta POS en caja abierta y calcula total (HTTP 201)."""
    resp = client.post(
        "/api/v1/pos/sales",
        json={
            "cash_register_id": 1,
            "products": [{"product_code": "7701234567890", "quantity": 2}],
            "payment_method": "efectivo",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["total"] == 5000.0


def test_ca4_rechaza_venta_en_caja_cerrada_400(client):
    """CA4: Caja cerrada (id=2 en seed) rechaza la venta."""
    resp = client.post(
        "/api/v1/pos/sales",
        json={
            "cash_register_id": 2,
            "products": [{"product_code": "7701234567890", "quantity": 1}],
            "payment_method": "efectivo",
        },
    )
    assert resp.status_code in (400, 409)
    assert resp.json()["success"] is False
