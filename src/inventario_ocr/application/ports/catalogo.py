"""Puertos de lectura (ISP: separados de los de escritura)."""
from __future__ import annotations

from typing import Protocol

from inventario_ocr.domain.models import ItemInventario


class LectorCatalogo(Protocol):
    def productos(self) -> list[str]: ...

    def alias(self) -> dict[str, str]:
        """Mapa `texto_ocr -> producto`."""
        ...


class LectorInventario(Protocol):
    def listar(self) -> list[ItemInventario]: ...
