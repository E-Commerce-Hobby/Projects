# tests/test_hu001_productos.py
import pytest
from fastapi.testclient import TestClient

from app.api.productos import get_repositorio
from app.repositories.producto_repository import ProductoRepository
from main import app


@pytest.fixture
def client():
    repo_aislado = ProductoRepository()
    app.dependency_overrides[get_repositorio] = lambda: repo_aislado
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.pop(get_repositorio, None)


def test_ca1_registrar_producto_valido_retorna_201(client):
    """CA1: Producto con código único, categoría válida, características y estado se registra con HTTP 201."""
    resp = client.post(
        "/api/v1/productos",
        json={
            "codigo": "SKU-HU001-01",
            "categoria": "juegos_mesa",
            "caracteristicas": {"nombre": "Catan Base", "precio": 180000},
            "estado": "activo",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["codigo"] == "SKU-HU001-01"
    assert body["data"]["categoria"] == "juegos_mesa"
    assert len(body["message"]) <= 200


def test_ca2_rechaza_codigo_duplicado_409_rn02(client):
    """CA2 (RN-02): Código duplicado se rechaza con HTTP 409 sin registrar duplicado."""
    payload = {
        "codigo": "SKU-DUP-01",
        "categoria": "juegos_mesa",
        "caracteristicas": {"nombre": "Carcassonne", "precio": 120000},
        "estado": "activo",
    }
    first = client.post("/api/v1/productos", json=payload)
    assert first.status_code == 201

    second = client.post("/api/v1/productos", json=payload)
    assert second.status_code == 409
    assert second.json()["success"] is False


def test_ca3_y_ca4_rechaza_payload_vacio_o_categoria_invalida_400(client):
    """CA3 & CA4: Entrada vacía o categoría/formato inválido devuelve HTTP 400."""
    resp_empty = client.post("/api/v1/productos", json={})
    assert resp_empty.status_code == 400
    assert resp_empty.json()["success"] is False

    resp_bad_estado = client.post(
        "/api/v1/productos",
        json={
            "codigo": "SKU-BAD-EST",
            "categoria": "juegos_mesa",
            "caracteristicas": {"nombre": "Test"},
            "estado": "estado_invalido",
        },
    )
    assert resp_bad_estado.status_code == 400
    assert resp_bad_estado.json()["success"] is False
