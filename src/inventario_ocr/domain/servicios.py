"""Reglas de negocio puras que involucran varios conceptos a la vez."""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import datetime

from inventario_ocr.domain.errors import ExistenciaInsuficiente
from inventario_ocr.domain.inventario import MovimientoInventario, OrigenMovimiento
from inventario_ocr.domain.producto import Producto


def variacion_neta_por_producto(movimientos: Iterable[MovimientoInventario]) -> dict[Producto, float]:
    neta: dict[Producto, float] = {}
    for m in movimientos:
        neta[m.producto] = neta.get(m.producto, 0.0) + m.variacion
    return neta


def movimientos_por_correccion(
    factura_id: str,
    antes: Iterable[MovimientoInventario],
    despues: Iterable[MovimientoInventario],
    fecha: datetime,
) -> list[MovimientoInventario]:
    """Solo la diferencia entre el efecto anterior de la factura y el corregido."""
    anterior = variacion_neta_por_producto(antes)
    nuevo = variacion_neta_por_producto(despues)
    movimientos = []
    for producto in anterior.keys() | nuevo.keys():
        diferencia = nuevo.get(producto, 0.0) - anterior.get(producto, 0.0)
        if diferencia != 0:
            movimientos.append(
                MovimientoInventario(producto, diferencia, OrigenMovimiento.CORRECCION_FACTURA, fecha, factura_id)
            )
    return movimientos


def exigir_existencia_suficiente(
    existencias: Mapping[Producto, float],
    movimientos: Iterable[MovimientoInventario],
) -> None:
    """Rechaza los movimientos si alguno dejaría un producto con existencia negativa."""
    for producto, variacion in variacion_neta_por_producto(movimientos).items():
        disponible = existencias.get(producto, 0.0)
        if disponible + variacion < 0:
            raise ExistenciaInsuficiente(producto.nombre, disponible, -variacion)
