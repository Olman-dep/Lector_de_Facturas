from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]


@dataclass(frozen=True, slots=True)
class Configuracion:
    ruta_excel: Path = RAIZ / "data" / "inventario.xlsx"
    idioma_ocr: str = "spa"
    tesseract_psm: int = 6
    tesseract_cmd: str | None = None
    umbral_similitud: float = 70.0

    @classmethod
    def desde_entorno(cls) -> "Configuracion":
        """Variables: INVENTARIO_EXCEL, OCR_IDIOMA, OCR_PSM, TESSERACT_CMD, UMBRAL_SIMILITUD."""
        base = cls()
        return cls(
            ruta_excel=Path(os.getenv("INVENTARIO_EXCEL", base.ruta_excel)),
            idioma_ocr=os.getenv("OCR_IDIOMA", base.idioma_ocr),
            tesseract_psm=int(os.getenv("OCR_PSM", base.tesseract_psm)),
            tesseract_cmd=os.getenv("TESSERACT_CMD") or None,
            umbral_similitud=float(os.getenv("UMBRAL_SIMILITUD", base.umbral_similitud)),
        )
