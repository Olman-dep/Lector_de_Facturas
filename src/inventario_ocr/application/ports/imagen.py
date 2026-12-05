from __future__ import annotations

from typing import Protocol


class PreprocesadorImagen(Protocol):
    def procesar(self, imagen: bytes) -> bytes:
        """Recibe la imagen original (bytes) y devuelve una imagen lista para OCR (bytes)."""
        ...
