# tests/test_hu010_calculo_total.py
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


def test_ca1_ca2_calcular_total_con_envio_200():
    """CA1 & CA2: Calcula subtotal, impuestos, envío y total de una orden existente."""
    oid = _crear_orden()
    resp = client.post(
        f"/api/v1/ordenes/{oid}/calcular-total",
        json={"costo_envio": 10000},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["total"] > 0


def test_ca7_cupon_mayor_al_total_nunca_es_negativo():
    """CA7: Cupón MEGA_BONO mayor al total deja total en 0 (nunca negativo)."""
    oid = _crear_orden()
    resp = client.post(
        f"/api/v1/ordenes/{oid}/calcular-total",
        json={"codigos_descuento": ["MEGA_BONO"]},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["total"] == 0


def test_orden_inexistente_retorna_404():
    """DoD: Calcular total de una orden inexistente retorna HTTP 404."""
    resp = client.post(
        "/api/v1/ordenes/ORD-INEXISTENTE/calcular-total",
        json={"costo_envio": 10000},
    )
    assert resp.status_code == 404
