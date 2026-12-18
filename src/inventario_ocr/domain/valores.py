"""Valores inmutables que se validan al crearse."""
from __future__ import annotations

from dataclasses import dataclass

from inventario_ocr.domain.errors import ValorInvalido


def _es_numero_valido(valor: float) -> bool:
    return valor == valor  # descarta NaN


@dataclass(frozen=True, slots=True)
class Cantidad:
    valor: float

    def __post_init__(self) -> None:
        if not _es_numero_valido(self.valor) or self.valor < 0:
            raise ValorInvalido(f"La cantidad debe ser un número mayor o igual a 0 (recibido: {self.valor}).")

    @property
    def es_cero(self) -> bool:
        return self.valor == 0


@dataclass(frozen=True, slots=True)
class Similitud:
    """Qué tanto se parece el texto leído a un producto del catálogo (0-100)."""

    valor: float

    def __post_init__(self) -> None:
        if not _es_numero_valido(self.valor) or not 0 <= self.valor <= 100:
            raise ValorInvalido(f"La similitud debe estar entre 0 y 100 (recibido: {self.valor}).")


@dataclass(frozen=True, slots=True)
class ConfianzaLectura:
    """Qué tan seguro estaba el lector de haber leído bien el texto (0-100)."""

    valor: float

    def __post_init__(self) -> None:
        if not _es_numero_valido(self.valor) or not 0 <= self.valor <= 100:
            raise ValorInvalido(f"La confianza de lectura debe estar entre 0 y 100 (recibido: {self.valor}).")
