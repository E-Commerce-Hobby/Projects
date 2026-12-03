# tests/test_hu020_despacho_envios.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def _crear_orden():
    resp = client.post(
        "/api/v1/ordenes",
        json={
            "id_cliente": "CLI-001",
            "productos": [{"id_producto": "PROD-001", "cantidad": 1, "precio_unitario": 50000}],
        },
    )
    assert resp.status_code == 201
    return resp.json()["data"]["id_orden"]


def test_ca1_ubicaciones_disponibles_para_orden_200():
    """CA1: Consulta ubicaciones que cubren todos los productos de la orden (HTTP 200)."""
    oid = _crear_orden()
    resp = client.get(f"/api/v1/envios/{oid}/ubicaciones-disponibles")
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_orden_inexistente_retorna_404():
    """DoD: Orden inexistente retorna HTTP 404."""
    resp = client.get("/api/v1/envios/ORD-NO-EXISTE/ubicaciones-disponibles")
    assert resp.status_code == 404
    assert resp.json()["success"] is False
