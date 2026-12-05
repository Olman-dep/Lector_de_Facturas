"""Traduce filas de la tabla editable a objetos del dominio (sin depender de Streamlit/pandas)."""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import Any

from inventario_ocr.domain.models import LineaConfirmada


def _vacio(valor: Any) -> bool:
    return valor is None or (isinstance(valor, float) and math.isnan(valor))


def filas_a_lineas(filas: Iterable[Mapping[str, Any]]) -> list[LineaConfirmada]:
    """Solo filas con `Incluir` marcado. Validaciones de negocio: en el caso de uso."""
    lineas = []
    for fila in filas:
        if not fila.get("Incluir"):
            continue
        producto = fila.get("Producto")
        cantidad = fila.get("Cantidad")
        texto = fila.get("Texto OCR")
        lineas.append(
            LineaConfirmada(
                texto_ocr="" if _vacio(texto) else str(texto),
                producto="" if _vacio(producto) else str(producto),
                cantidad=0.0 if _vacio(cantidad) else float(cantidad),
            )
        )
    return lineas
