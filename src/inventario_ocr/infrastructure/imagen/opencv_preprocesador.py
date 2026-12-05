from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from inventario_ocr.domain.errors import ImagenInvalidaError


@dataclass(frozen=True, slots=True)
class ConfigPreprocesamiento:
    factor_escala: float = 2.0
    max_lado: int = 3000          # evita imágenes gigantes con fotos de celular
    denoise: int = 10             # fuerza de fastNlMeansDenoising (0 = desactivado)
    binarizar: bool = True
    bloque: int = 31              # adaptiveThreshold: debe ser impar
    constante: int = 15


class PreprocesadorOpenCV:
    """Gris -> escala -> reducción de ruido -> binarización adaptativa."""

    def __init__(self, config: ConfigPreprocesamiento | None = None) -> None:
        self._cfg = config or ConfigPreprocesamiento()

    def procesar(self, imagen: bytes) -> bytes:
        cfg = self._cfg
        matriz = cv2.imdecode(np.frombuffer(imagen, np.uint8), cv2.IMREAD_GRAYSCALE)
        if matriz is None:
            raise ImagenInvalidaError("No se pudo leer la imagen. Usa JPG o PNG.")

        alto, ancho = matriz.shape
        escala = min(cfg.factor_escala, cfg.max_lado / max(alto, ancho))
        if abs(escala - 1.0) > 0.01:
            interpolacion = cv2.INTER_CUBIC if escala > 1 else cv2.INTER_AREA
            matriz = cv2.resize(matriz, None, fx=escala, fy=escala, interpolation=interpolacion)

        if cfg.denoise > 0:
            matriz = cv2.fastNlMeansDenoising(matriz, None, cfg.denoise)

        if cfg.binarizar:
            matriz = cv2.adaptiveThreshold(
                matriz, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, cfg.bloque, cfg.constante,
            )

        ok, buffer = cv2.imencode(".png", matriz)
        if not ok:
            raise ImagenInvalidaError("No se pudo procesar la imagen.")
        return buffer.tobytes()
