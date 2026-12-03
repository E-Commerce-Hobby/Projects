# tests/test_hu030_roles_permisos.py
import uuid
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_sin_token_retorna_401():
    """DoD: Intentar asignar rol sin token JWT retorna HTTP 401."""
    resp = client.patch(
        "/api/v1/auth/roles",
        json={"id_usuario": 1, "rol": "cajero"},
    )
    assert resp.status_code == 401


def test_ca2_cliente_sin_rol_admin_retorna_403():
    """CA2: Usuario con rol 'cliente' no puede asignar roles (HTTP 403)."""
    correo = f"no_admin_{uuid.uuid4().hex[:8]}@hobbyvault.com"
    client.post(
        "/api/v1/clientes/",
        json={"nombre": "Cliente Normal", "correo": correo, "contrasena": "Password123!"},
    )
    token = client.post(
        "/api/v1/auth/login",
        json={"correo": correo, "contrasena": "Password123!"},
    ).json()["data"]["token_acceso"]

    resp = client.patch(
        "/api/v1/auth/roles",
        headers={"Authorization": f"Bearer {token}"},
        json={"id_usuario": 1, "rol": "cajero"},
    )
    assert resp.status_code == 403
    assert resp.json()["success"] is False
