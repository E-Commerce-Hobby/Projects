from copy import deepcopy
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.repositories import reserva_repository as repo
from main import app

cliente = TestClient(app)

INVENTARIO_BASE = {
    "PROD-001": {"disponible": 10, "reservado": 0},
    "PROD-002": {"disponible": 2, "reservado": 0},
}


@pytest.fixture(autouse=True)
def limpiar_estado_reservas():
    """Restaura el inventario y las reservas en memoria antes de cada prueba."""
    repo.inventario_db.clear()
    repo.inventario_db.update(deepcopy(INVENTARIO_BASE))
    repo.reservas_db.clear()
    repo.reserva_id_counter = 1
    yield


def test_ca1_reserva_exitosa_actualiza_stock_y_expiracion_15_min():
    """CA1: Resta disponible, suma reservado y retorna fecha_expiracion (+15 min)."""
    antes = datetime.now(timezone.utc)
    respuesta = cliente.post(
        "/api/v1/reservas/",
        json={"id_producto": "PROD-001", "cantidad": 3},
    )
    despues = datetime.now(timezone.utc)

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["success"] is True
    datos = cuerpo["data"]
    assert datos["id_producto"] == "PROD-001"
    assert datos["cantidad"] == 3
    assert datos["estado"] == "activa"

    expiracion = datetime.fromisoformat(datos["fecha_expiracion"])
    assert antes + timedelta(minutes=14, seconds=55) <= expiracion <= despues + timedelta(minutes=15, seconds=5)

    # Verificar que disponible pasó de 10 -> 7 y reservado de 0 -> 3
    inv = cliente.get("/api/v1/reservas/inventario/PROD-001").json()["data"]
    assert inv["disponible"] == 7
    assert inv["reservado"] == 3


def test_ca2_stock_insuficiente_rechaza_sin_modificar_e_informa_disponible_rn01():
    """CA2 (RN-01): Si disponible < solicitado, responde 409 sin alterar stock e informa disponible."""
    respuesta = cliente.post(
        "/api/v1/reservas/",
        json={"id_producto": "PROD-002", "cantidad": 5},
    )

    assert respuesta.status_code == 409
    cuerpo = respuesta.json()
    assert cuerpo["success"] is False
    assert "RN-01" in cuerpo["message"]
    assert "2" in cuerpo["message"]
    assert cuerpo["data"]["disponible_actual"] == 2

    # Stock intacto
    assert repo.inventario_db["PROD-002"] == {"disponible": 2, "reservado": 0}


def test_ca3_liberacion_reserva_expirada_devuelve_unidades_a_disponible():
    """CA3: Al cumplirse los 15 minutos sin pago confirmado, devuelve reservado -> disponible."""
    # 1. Crear reserva de 4 unidades de PROD-001 (disponible: 10 -> 6, reservado: 0 -> 4)
    res_crear = cliente.post(
        "/api/v1/reservas/",
        json={"id_producto": "PROD-001", "cantidad": 4},
    )
    assert res_crear.status_code == 201
    assert repo.inventario_db["PROD-001"] == {"disponible": 6, "reservado": 4}

    # 2. Antes de los 15 min (minutos_adelanto=0) NO debe liberarse
    res_antes = cliente.post("/api/v1/reservas/liberar-vencidas", json={"minutos_adelanto": 0})
    assert res_antes.status_code == 200
    assert res_antes.json()["data"]["total_liberadas"] == 0
    assert repo.inventario_db["PROD-001"] == {"disponible": 6, "reservado": 4}

    # 3. Al cumplirse el tiempo límite (+16 min, dentro del margen de 1 min tras expirar)
    res_despues = cliente.post("/api/v1/reservas/liberar-vencidas", json={"minutos_adelanto": 16})
    assert res_despues.status_code == 200
    datos_lib = res_despues.json()["data"]
    assert datos_lib["total_liberadas"] == 1
    assert datos_lib["reservas_liberadas"][0]["estado"] == "expirada"

    # 4. Unidades devueltas a disponible (disponible: 10, reservado: 0)
    inv = cliente.get("/api/v1/reservas/inventario/PROD-001").json()["data"]
    assert inv["disponible"] == 10
    assert inv["reservado"] == 0


def test_ca4_rechaza_cantidad_cero_negativa_o_no_entera():
    """CA4: Cantidad <= 0 o decimal es rechazada con HTTP 400."""
    for valor_invalido in (0, -2, 1.5, "dos"):
        res = cliente.post(
            "/api/v1/reservas/",
            json={"id_producto": "PROD-001", "cantidad": valor_invalido},
        )
        assert res.status_code == 400
        assert res.json()["success"] is False


def test_rechazos_entrada_vacia_y_producto_inexistente():
    """DoD: Entrada vacía retorna 400 y producto sin inventario retorna 404."""
    res_vacio = cliente.post("/api/v1/reservas/", json={})
    assert res_vacio.status_code == 400

    res_404 = cliente.post(
        "/api/v1/reservas/",
        json={"id_producto": "PROD-INEXISTENTE", "cantidad": 1},
    )
    assert res_404.status_code == 404
    assert res_404.json()["success"] is False
