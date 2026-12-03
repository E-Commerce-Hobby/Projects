# tests/test_hu008_autenticacion.py
import uuid
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca1_login_exitoso_retorna_jwt_200():
    """CA1: Credenciales válidas retornan HTTP 200 con token JWT y rol."""
    correo = f"login_{uuid.uuid4().hex[:8]}@hobbyvault.com"
    reg = client.post(
        "/api/v1/clientes/",
        json={"nombre": "Login User", "correo": correo, "contrasena": "Password123!"},
    )
    assert reg.status_code == 201

    resp = client.post(
        "/api/v1/auth/login",
        json={"correo": correo, "contrasena": "Password123!"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert "token_acceso" in body["data"]
    assert body["data"]["rol"] == "cliente"


def test_ca2_login_credenciales_invalidas_401():
    """CA2: Contraseña incorrecta o correo no registrado retorna HTTP 401."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"correo": "inexistente@hobbyvault.com", "contrasena": "WrongPassword1!"},
    )
    assert resp.status_code == 401
    assert resp.json()["success"] is False


def test_ca3_login_payload_vacio_400():
    """CA3: Entrada vacía retorna HTTP 400."""
    resp = client.post("/api/v1/auth/login", json={})
    assert resp.status_code == 400
    assert resp.json()["success"] is False
