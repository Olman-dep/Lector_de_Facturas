from __future__ import annotations

from typing import Protocol, Sequence

from inventario_ocr.domain.models import LineaDetectada, LineaOCR


class ParserFactura(Protocol):
    def parsear(self, lineas: Sequence[LineaOCR]) -> list[LineaDetectada]: ...
