# tests/test_hu009_carrito.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca1_ca2_agregar_consultar_y_eliminar_producto_carrito():
    """CA1 & CA2: Agrega producto al carrito, consulta contenido y permite eliminar."""
    add = client.post(
        "/api/v1/carrito/productos",
        json={"id_producto": "PROD-001", "cantidad": 1},
    )
    assert add.status_code in (200, 201)
    assert add.json()["success"] is True

    get_resp = client.get("/api/v1/carrito/")
    assert get_resp.status_code == 200
    assert get_resp.json()["success"] is True

    del_resp = client.delete("/api/v1/carrito/productos/PROD-001")
    assert del_resp.status_code == 200


def test_ca4_rechaza_cantidad_invalida_400():
    """CA4: Cantidad <= 0 o payload vacío devuelve HTTP 400."""
    assert client.post("/api/v1/carrito/productos", json={}).status_code == 400
    resp = client.post(
        "/api/v1/carrito/productos",
        json={"id_producto": "PROD-001", "cantidad": 0},
    )
    assert resp.status_code == 400
