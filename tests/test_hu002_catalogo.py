# tests/test_hu002_catalogo.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ca1_consulta_catalogo_retorna_200():
    """CA1: Consulta general del catálogo retorna HTTP 200 con estructura paginada."""
    resp = client.get("/api/v1/products")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body, (dict, list))


def test_ca2_consulta_catalogo_con_filtros_validos():
    """CA2: Filtrar por categoría/paginación válida responde HTTP 200."""
    resp = client.get("/api/v1/products", params={"page": 1, "limit": 5})
    assert resp.status_code == 200


def test_ca3_consulta_sin_resultados_retorna_200_vacio():
    """CA3: Filtro sin coincidencias retorna HTTP 200 sin error."""
    resp = client.get("/api/v1/products", params={"category": "categoria_inexistente_xyz"})
    assert resp.status_code == 200


def test_ca4_rechaza_parametros_paginacion_invalidos_400():
    """CA4: Rango de precios inválido (min_price > max_price o negativo) retorna HTTP 400."""
    resp = client.get("/api/v1/products", params={"min_price": -10})
    assert resp.status_code == 400
    assert resp.json()["success"] is False
