# tests/test_hu007_registro_clientes.py
import uuid
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca1_registro_cliente_valido_sin_exponer_contrasena_201():
    """CA1: Registra cliente válido (HTTP 201) y nunca expone la contraseña en la respuesta."""
    correo = f"cliente_{uuid.uuid4().hex[:8]}@hobbyvault.com"
    resp = client.post(
        "/api/v1/clientes/",
        json={
            "nombre": "Carlos Cliente",
            "correo": correo,
            "contrasena": "Password123!",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["correo"] == correo
    assert "contrasena" not in body["data"]


def test_ca2_rechaza_correo_duplicado_409_rn05():
    """CA2 (RN-05): No permite registrar dos cuentas con el mismo correo (HTTP 409)."""
    correo = f"dup_{uuid.uuid4().hex[:8]}@hobbyvault.com"
    payload = {"nombre": "Dup User", "correo": correo, "contrasena": "Password123!"}
    assert client.post("/api/v1/clientes/", json=payload).status_code == 201

    resp_dup = client.post("/api/v1/clientes/", json=payload)
    assert resp_dup.status_code == 409
    assert resp_dup.json()["success"] is False


def test_ca3_rechaza_datos_invalidos_o_vacios_400():
    """CA3: Correo con formato inválido o payload vacío retorna HTTP 400."""
    assert client.post("/api/v1/clientes/", json={}).status_code == 400
    resp_bad = client.post(
        "/api/v1/clientes/",
        json={"nombre": "Test", "correo": "correo-invalido", "contrasena": "123"},
    )
    assert resp_bad.status_code == 400
