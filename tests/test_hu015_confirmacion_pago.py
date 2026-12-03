# tests/test_hu015_confirmacion_pago.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_rechaza_firma_invalida_o_datos_faltantes():
    """CA4: Confirmación con firma inválida o incompleta es rechazada."""
    resp = client.post(
        "/api/v1/pagos/confirmar",
        json={
            "firma": "FIRMA-INVALIDA-XYZ",
            "id_transaccion": "TX-TEST-001",
            "id_orden": "ORD-TEST-001",
            "estado": "aprobado",
            "monto": 100000,
        },
    )
    assert resp.status_code in (400, 401, 403)
    assert resp.json()["success"] is False


def test_consulta_duplicados_y_notificaciones_200():
    """CA3: Endpoints de auditoría de duplicados y notificaciones responden HTTP 200."""
    assert client.get("/api/v1/pagos/duplicados").status_code == 200
    assert client.get("/api/v1/pagos/notificaciones-ventas").status_code == 200
