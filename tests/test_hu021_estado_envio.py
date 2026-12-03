# tests/test_hu021_estado_envio.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca4_guia_inexistente_o_estado_invalido_rechaza():
    """CA4: Guía inexistente o estado no permitido rechaza la actualización y registra el motivo."""
    resp = client.patch(
        "/api/v1/envios/estado",
        json={"numero_guia": "GUIA-NO-EXISTE-999", "estado": "despachado"},
    )
    assert resp.status_code in (400, 404)
    assert resp.json()["success"] is False

    resp_bad = client.patch("/api/v1/envios/estado", json={})
    assert resp_bad.status_code == 400


def test_consulta_actualizaciones_rechazadas_200():
    """Auditoría CA4: Endpoint de actualizaciones rechazadas responde HTTP 200."""
    resp = client.get("/api/v1/envios/actualizaciones-rechazadas")
    assert resp.status_code == 200
    assert resp.json()["success"] is True
