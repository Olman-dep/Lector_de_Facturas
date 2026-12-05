from __future__ import annotations

import io

import pytesseract
from PIL import Image
from pytesseract import Output, TesseractError, TesseractNotFoundError

from inventario_ocr.domain.errors import MotorOCRNoDisponibleError
from inventario_ocr.domain.models import PalabraOCR


class MotorTesseract:
    def __init__(
        self, idioma: str = "spa", psm: int = 6, tesseract_cmd: str | None = None
    ) -> None:
        self._idioma = idioma
        self._config = f"--psm {psm}"
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def extraer_palabras(self, imagen: bytes) -> list[PalabraOCR]:
        try:
            datos = pytesseract.image_to_data(
                Image.open(io.BytesIO(imagen)),
                lang=self._idioma,
                config=self._config,
                output_type=Output.DICT,
            )
        except TesseractNotFoundError as exc:
            raise MotorOCRNoDisponibleError(
                "Tesseract no está instalado o no está en el PATH "
                "(en Windows, define TESSERACT_CMD con la ruta al .exe)."
            ) from exc
        except TesseractError as exc:
            raise MotorOCRNoDisponibleError(
                f"Tesseract falló. ¿Está instalado el idioma '{self._idioma}'? "
                "Revisa `tesseract --list-langs`."
            ) from exc

        palabras = []
        for i, texto in enumerate(datos["text"]):
            if not texto.strip():
                continue
            palabras.append(
                PalabraOCR(
                    texto=texto,
                    x=int(datos["left"][i]),
                    y=int(datos["top"][i]),
                    ancho=int(datos["width"][i]),
                    alto=int(datos["height"][i]),
                    confianza=float(datos["conf"][i]),
                )
            )
        return palabras
