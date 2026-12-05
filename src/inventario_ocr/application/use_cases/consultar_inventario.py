from __future__ import annotations

from inventario_ocr.application.ports.catalogo import LectorInventario
from inventario_ocr.domain.models import ItemInventario


class ConsultarInventario:
    def __init__(self, lector: LectorInventario) -> None:
        self._lector = lector

    def ejecutar(self) -> list[ItemInventario]:
        return self._lector.listar()
