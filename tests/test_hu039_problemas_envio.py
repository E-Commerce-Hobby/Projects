# tests/test_hu039_problemas_envio.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca4_rechaza_guia_inexistente_o_tipo_invalido():
    """CA4: Número de guía inexistente o tipo fuera de 'pérdida'/'devolución' es rechazado."""
    resp = client.post(
        "/api/v1/envios/problemas",
        json={
            "numero_guia": "GUIA-INEXISTENTE-39",
            "tipo": "pérdida",
            "descripcion": "Paquete extraviado",
            "operador": "Operador 1",
        },
    )
    assert resp.status_code in (400, 404)
    assert resp.json()["success"] is False

    assert client.post("/api/v1/envios/problemas", json={}).status_code == 400


def test_consulta_problemas_envio_200():
    """Consulta del registro de incidencias de envío responde HTTP 200."""
    resp = client.get("/api/v1/envios/problemas")
    assert resp.status_code == 200
    assert resp.json()["success"] is True
