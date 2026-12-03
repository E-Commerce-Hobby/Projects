# tests/test_hu028_perfil.py
import uuid
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def _crear_y_loguear():
    correo = f"perfil_{uuid.uuid4().hex[:8]}@hobbyvault.com"
    reg = client.post(
        "/api/v1/clientes/",
        json={"nombre": "Perfil User", "correo": correo, "contrasena": "Password123!"},
    )
    assert reg.status_code == 201
    uid = reg.json()["data"].get("id_usuario") or reg.json()["data"].get("id")
    login = client.post(
        "/api/v1/auth/login",
        json={"correo": correo, "contrasena": "Password123!"},
    )
    assert login.status_code == 200
    token = login.json()["data"]["token_acceso"]
    return uid, token


def test_ca1_y_ca4_consultar_y_actualizar_perfil_propio_200():
    """CA1 & CA4: Cliente autenticado consulta su perfil sin contraseña y actualiza nombre."""
    uid, token = _crear_y_loguear()
    headers = {"Authorization": f"Bearer {token}"}

    res_get = client.get(f"/api/v1/clientes/{uid}/perfil", headers=headers)
    assert res_get.status_code == 200
    assert "contrasena" not in res_get.json()["data"]

    res_patch = client.patch(
        f"/api/v1/clientes/{uid}/perfil",
        headers=headers,
        json={"nombre": "Perfil Editado"},
    )
    assert res_patch.status_code == 200
    assert res_patch.json()["data"]["nombre"] == "Perfil Editado"


def test_ca2_y_ca5_rechaza_acceso_a_perfil_de_otro_usuario_403():
    """CA2 & CA5: Intentar ver o editar el perfil de otro usuario retorna HTTP 403."""
    uid1, token1 = _crear_y_loguear()
    uid2, _ = _crear_y_loguear()
    headers = {"Authorization": f"Bearer {token1}"}

    assert client.get(f"/api/v1/clientes/{uid2}/perfil", headers=headers).status_code == 403
    assert (
        client.patch(
            f"/api/v1/clientes/{uid2}/perfil",
            headers=headers,
            json={"nombre": "Hack"},
        ).status_code
        == 403
    )


def test_ca3_sin_token_retorna_401():
    """CA3: Consulta sin token válido retorna HTTP 401."""
    resp = client.get("/api/v1/clientes/1/perfil")
    assert resp.status_code == 401
