# tests/test_hu005_disponibilidad.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca1_disponibilidad_total_producto_con_stock():
    """CA1: Consulta disponibilidad total de producto existente con stock positivo (HTTP 200)."""
    resp = client.get("/api/v1/disponibilidad/PROD-001")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["id_producto"] == "PROD-001"
    assert body["data"]["total_disponible"] >= 0
    assert isinstance(body["data"]["ubicaciones"], list)


def test_ca2_disponibilidad_producto_sin_inventario_retorna_cero():
    """CA2: Producto existente sin stock disponible retorna total_disponible == 0 (HTTP 200)."""
    resp = client.get("/api/v1/disponibilidad/PROD-003")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["total_disponible"] == 0


def test_ca3_disponibilidad_producto_inexistente_404():
    """CA3: Producto inexistente en catálogo retorna HTTP 404."""
    resp = client.get("/api/v1/disponibilidad/PROD-NO-EXISTE")
    assert resp.status_code == 404
    assert resp.json()["success"] is False


def test_ca4_verificar_venta_stock_insuficiente_409_rn01():
    """CA4 (RN-01): Verificar venta con cantidad mayor al stock disponible retorna HTTP 409."""
    resp = client.post(
        "/api/v1/disponibilidad/verificar-venta",
        json={
            "canal": "ecommerce",
            "productos": [{"id_producto": "PROD-001", "cantidad": 99999}],
        },
    )
    assert resp.status_code == 409
    assert resp.json()["success"] is False
