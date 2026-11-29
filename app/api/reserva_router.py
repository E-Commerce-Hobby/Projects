from fastapi import APIRouter, Body, status
from app.domain.reserva_schema import LiberacionReservasEntrada, ReservaCreacion
from app.services.reserva_service import (
    consultar_stock_disponible,
    ejecutar_liberacion_vencidas,
    solicitar_reserva_temporal,
)

router = APIRouter(prefix="/api/v1/reservas", tags=["Reservas"])


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    summary="Crear reserva temporal de producto (HU-004)",
    description=(
        "Reserva temporalmente las unidades solicitadas de un producto durante 15 minutos "
        "(resta de disponible y suma a reservado). Valida stock disponible (RN-01) y libera "
        "automáticamente reservas vencidas."
    ),
    responses={
        201: {
            "description": "Reserva temporal creada exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Reserva temporal creada exitosamente.",
                        "data": {
                            "id": 1,
                            "id_producto": "PROD-001",
                            "cantidad": 2,
                            "fecha_expiracion": "2026-11-20T22:00:00+00:00",
                            "estado": "activa",
                        },
                    }
                }
            },
        },
        400: {
            "description": "Cantidad inválida (menor o igual a 0, no entera) o datos faltantes",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "Valor inválido en el campo 'cantidad'.",
                        "data": None,
                    }
                }
            },
        },
        404: {
            "description": "Producto sin inventario registrado",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "El producto solicitado no tiene inventario registrado.",
                        "data": ["id_producto"],
                    }
                }
            },
        },
        409: {
            "description": "Stock insuficiente (RN-01)",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "Stock insuficiente (RN-01). Cantidad disponible actual: 2.",
                        "data": {
                            "id_producto": "PROD-002",
                            "disponible_actual": 2,
                        },
                    }
                }
            },
        },
    },
)
def crear_reserva_temporal(datos: ReservaCreacion):
    reserva = solicitar_reserva_temporal(datos)
    return {
        "success": True,
        "message": "Reserva temporal creada exitosamente.",
        "data": reserva,
    }


@router.get(
    "/inventario/{id_producto}",
    status_code=status.HTTP_200_OK,
    summary="Consultar stock disponible y reservado de un producto",
    description=(
        "Retorna las unidades disponibles y reservadas del producto tras liberar "
        "cualquier reserva temporal vencida."
    ),
)
def obtener_inventario_producto(id_producto: str):
    stock = consultar_stock_disponible(id_producto)
    return {
        "success": True,
        "message": "Inventario consultado exitosamente.",
        "data": stock,
    }


@router.post(
    "/liberar-vencidas",
    status_code=status.HTTP_200_OK,
    summary="Liberar reservas temporales vencidas (HU-004: CA3)",
    description=(
        "Devuelve a 'disponible' las unidades de todas las reservas activas que hayan "
        "alcanzado su fecha de expiración (15 minutos). Además el sistema ejecuta esta "
        "liberación automáticamente cada 30 segundos en segundo plano. "
        "El campo opcional 'minutos_adelanto' (0 por defecto) permite verificar CA3 sin esperar 15 minutos."
    ),
    responses={
        200: {
            "description": "Liberación ejecutada exitosamente (CA3)",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Se liberaron 1 reservas vencidas y sus unidades volvieron a disponible.",
                        "data": {
                            "total_liberadas": 1,
                            "reservas_liberadas": [
                                {
                                    "id": 1,
                                    "id_producto": "PROD-001",
                                    "cantidad": 2,
                                    "fecha_expiracion": "2026-11-29T00:15:00+00:00",
                                    "estado": "expirada",
                                }
                            ],
                        },
                    }
                }
            },
        },
        400: {
            "description": "Parámetro minutos_adelanto inválido",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "Valor inválido en el campo 'minutos_adelanto'.",
                        "data": None,
                    }
                }
            },
        },
    },
)
def liberar_reservas_vencidas_endpoint(
    datos: LiberacionReservasEntrada = Body(default_factory=LiberacionReservasEntrada),
):
    resultado = ejecutar_liberacion_vencidas(minutos_adelanto=datos.minutos_adelanto)
    total = resultado["total_liberadas"]
    if total == 0:
        mensaje = "No hay reservas vencidas pendientes por liberar."
    else:
        mensaje = f"Se liberaron {total} reservas vencidas y sus unidades volvieron a disponible."
    return {
        "success": True,
        "message": mensaje,
        "data": resultado,
    }