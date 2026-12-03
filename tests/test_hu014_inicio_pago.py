# tests/test_hu014_inicio_pago.py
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


def test_ca1_iniciar_pago_valido_retorna_201():
    """CA1: Inicia intento de pago para orden en 'pendiente de pago' (HTTP 201)."""
    oid = _crear_orden()
    resp = client.post(
        "/api/v1/pagos/iniciar",
        json={
            "id_orden": oid,
            "monto": 100000,
            "metodo_pago": "tarjeta_credito",
            "simular_timeout_pasarela": False,
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["id_orden"] == oid
    assert body["data"]["estado"] == "iniciado"


def test_ca3_timeout_pasarela_retorna_503():
    """CA3: Timeout simulado de pasarela retorna HTTP 503."""
    oid = _crear_orden()
    resp = client.post(
        "/api/v1/pagos/iniciar",
        json={
            "id_orden": oid,
            "monto": 100000,
            "metodo_pago": "tarjeta_credito",
            "simular_timeout_pasarela": True,
        },
    )
    assert resp.status_code == 503
    assert resp.json()["success"] is False


def test_ca4_payload_vacio_o_monto_invalido_400():
    """CA4: Entrada vacía o monto <= 0 retorna HTTP 400."""
    assert client.post("/api/v1/pagos/iniciar", json={}).status_code == 400
    oid = _crear_orden()
    resp = client.post(
        "/api/v1/pagos/iniciar",
        json={
            "id_orden": oid,
            "monto": 0,
            "metodo_pago": "tarjeta_credito",
            "simular_timeout_pasarela": False,
        },
    )
    assert resp.status_code == 400
