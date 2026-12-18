"""Inventario: el stock es la suma de movimientos, nunca un número editado a ciegas."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum

from inventario_ocr.domain.errors import ValorInvalido
from inventario_ocr.domain.producto import Producto


class OrigenMovimiento(str, Enum):
    FACTURA = "factura"                        # entra por una factura confirmada
    AJUSTE_MANUAL = "ajuste_manual"            # suma o resta hecha a mano
    CORRECCION_FACTURA = "correccion_factura"  # diferencia al corregir una factura


@dataclass(frozen=True, slots=True)
class MovimientoInventario:
    producto: Producto
    variacion: float  # positiva suma, negativa resta
    origen: OrigenMovimiento
    fecha: datetime
    factura_id: str | None = None

    def __post_init__(self) -> None:
        if self.variacion == 0 or self.variacion != self.variacion:
            raise ValorInvalido("Un movimiento no puede tener variación 0.")

    @classmethod
    def ajuste_manual(cls, producto: Producto, variacion: float) -> "MovimientoInventario":
        return cls(producto, variacion, OrigenMovimiento.AJUSTE_MANUAL, datetime.now(timezone.utc))


@dataclass(frozen=True, slots=True)
class Existencia:
    """Cuánto hay hoy de un producto."""

    producto: Producto
    cantidad: float
    ultimo_movimiento: datetime | None
