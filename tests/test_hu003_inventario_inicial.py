# tests/test_hu003_inventario_inicial.py
import pytest
from fastapi.testclient import TestClient

from app.api.inventory import get_inventory_repository
from app.repositories.inventory_repository import InventoryRepository
from main import app


@pytest.fixture
def client():
    repo_aislado = InventoryRepository()
    app.dependency_overrides[get_inventory_repository] = lambda: repo_aislado
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.pop(get_inventory_repository, None)


def test_ca1_registro_inventario_inicial_exitoso_201(client):
    """CA1: Producto y ubicación válidos con cantidad >= 0 registra stock inicial con HTTP 201."""
    resp = client.post(
        "/api/v1/inventory",
        json={"product_id": 1, "location_id": 1, "quantity": 25},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["product_id"] == 1
    assert body["location_id"] == 1
    assert body["quantity"] == 25


def test_ca2_rechaza_registro_duplicado_409(client):
    """CA2: Si ya existe inventario para (producto, ubicación), rechaza con HTTP 409."""
    payload = {"product_id": 1, "location_id": 1, "quantity": 10}
    assert client.post("/api/v1/inventory", json=payload).status_code == 201

    resp_dup = client.post("/api/v1/inventory", json=payload)
    assert resp_dup.status_code == 409
    assert resp_dup.json()["success"] is False


def test_ca3_rechaza_cantidad_negativa_400_rn01(client):
    """CA3 (RN-01): Cantidad negativa devuelve HTTP 400."""
    resp = client.post(
        "/api/v1/inventory",
        json={"product_id": 1, "location_id": 2, "quantity": -3},
    )
    assert resp.status_code == 400
    assert resp.json()["success"] is False


def test_ca4_rechaza_producto_o_ubicacion_inexistente_404(client):
    """CA4: Producto o ubicación inexistente devuelve HTTP 404."""
    resp_prod = client.post(
        "/api/v1/inventory",
        json={"product_id": 999, "location_id": 1, "quantity": 10},
    )
    assert resp_prod.status_code == 404

    resp_loc = client.post(
        "/api/v1/inventory",
        json={"product_id": 1, "location_id": 999, "quantity": 10},
    )
    assert resp_loc.status_code == 404
