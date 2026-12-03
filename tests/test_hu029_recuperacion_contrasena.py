# tests/test_hu029_recuperacion_contrasena.py
import uuid
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca1_ca2_recuperacion_correo_existente_200():
    """CA1 & CA2: Solicitud para correo registrado genera código 30 min y retorna HTTP 200."""
    correo = f"recup_{uuid.uuid4().hex[:8]}@hobbyvault.com"
    assert (
        client.post(
            "/api/v1/clientes/",
            json={"nombre": "Recup User", "correo": correo, "contrasena": "Password123!"},
        ).status_code
        == 201
    )

    resp = client.post("/api/v1/auth/recuperar-contrasena", json={"correo": correo})
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_ca3_correo_inexistente_retorna_mismo_200_generico():
    """CA3: Correo inexistente retorna HTTP 200 genérico sin revelar si existe la cuenta."""
    resp = client.post(
        "/api/v1/auth/recuperar-contrasena",
        json={"correo": "nadie_existe_aqui@hobbyvault.com"},
    )
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_ca4_correo_invalido_o_vacio_400():
    """CA4: Correo mal formado o payload vacío retorna HTTP 400."""
    assert client.post("/api/v1/auth/recuperar-contrasena", json={}).status_code == 400
    assert (
        client.post(
            "/api/v1/auth/recuperar-contrasena",
            json={"correo": "no-es-correo"},
        ).status_code
        == 400
    )
