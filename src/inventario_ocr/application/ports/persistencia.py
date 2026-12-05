"""Puertos de escritura y unidad de trabajo (transacción lógica)."""
from __future__ import annotations

from datetime import datetime
from typing import Callable, ContextManager, Protocol

from inventario_ocr.domain.models import RegistroHistorial


class RepositorioInventario(Protocol):
    def sumar_stock(self, producto: str, cantidad: float, fecha: datetime) -> None:
        """Lanza ProductoDesconocidoError si el producto no existe."""
        ...


class RepositorioHistorial(Protocol):
    def agregar(self, registro: RegistroHistorial) -> None: ...


class RepositorioAlias(Protocol):
    def guardar(self, texto_ocr: str, producto: str) -> bool:
        """Crea o actualiza el alias. Devuelve True si hubo cambio."""
        ...


class UnidadDeTrabajo(Protocol):
    """Agrupa los repositorios; nada es definitivo hasta `commit()`."""

    inventario: RepositorioInventario
    historial: RepositorioHistorial
    alias: RepositorioAlias

    def __enter__(self) -> "UnidadDeTrabajo": ...

    def __exit__(self, *exc_info: object) -> None: ...

    def commit(self) -> None: ...


FabricaUnidadDeTrabajo = Callable[[], "UnidadDeTrabajo"]
