from __future__ import annotations

from typing import Protocol

from inventario_ocr.domain.models import PalabraOCR


class MotorOCR(Protocol):
    def extraer_palabras(self, imagen: bytes) -> list[PalabraOCR]: ...
