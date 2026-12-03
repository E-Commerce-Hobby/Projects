# tests/test_hu011_estados_orden.py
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


def test_ca1_transicion_valida_pago_aprobado_200():
    """CA1: Evento 'pago aprobado' desde 'Pagos' actualiza estado de la orden (HTTP 200)."""
    oid = _crear_orden()
    resp = client.patch(
        f"/api/v1/ordenes/{oid}/estado",
        json={"origen": "Pagos", "evento": "pago aprobado"},
    )
    assert resp.status_code == 200
    assert resp.json()["success"] is True

    eventos = client.get(f"/api/v1/ordenes/{oid}/eventos")
    assert eventos.status_code == 200


def test_ca2_origen_o_evento_invalido_400():
    """CA2: Origen desconocido o payload vacío retorna HTTP 400."""
    oid = _crear_orden()
    assert client.patch(f"/api/v1/ordenes/{oid}/estado", json={}).status_code == 400
    resp = client.patch(
        f"/api/v1/ordenes/{oid}/estado",
        json={"origen": "OrigenInvalido", "evento": "pago aprobado"},
    )
    assert resp.status_code == 400


def test_orden_inexistente_404():
    """DoD: Actualizar estado de orden inexistente retorna HTTP 404."""
    resp = client.patch(
        "/api/v1/ordenes/ORD-NO-EXISTE/estado",
        json={"origen": "Pagos", "evento": "pago aprobado"},
    )
    assert resp.status_code == 404
