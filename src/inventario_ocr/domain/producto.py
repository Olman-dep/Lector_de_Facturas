"""Catálogo: productos, alias aprendidos y sugerencias."""
from __future__ import annotations

from dataclasses import dataclass

from inventario_ocr.domain.errors import ValorInvalido
from inventario_ocr.domain.valores import Similitud


@dataclass(frozen=True, slots=True)
class Producto:
    nombre: str

    def __post_init__(self) -> None:
        if not self.nombre or not self.nombre.strip():
            raise ValorInvalido("El producto necesita un nombre.")
        object.__setattr__(self, "nombre", self.nombre.strip())


@dataclass(frozen=True, slots=True)
class AliasProducto:
    """Forma en que una factura suele escribir un producto. Se aprende al corregir."""

    texto: str
    producto: Producto


@dataclass(frozen=True, slots=True)
class SugerenciaDeProducto:
    """Producto que el sistema cree que corresponde a una línea (o ninguno)."""

    producto: Producto | None
    similitud: Similitud

    @property
    def hay_sugerencia(self) -> bool:
        return self.producto is not None
