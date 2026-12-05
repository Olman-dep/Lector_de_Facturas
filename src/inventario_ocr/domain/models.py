"""Entidades y objetos de valor del dominio. Sin dependencias externas."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class OrigenCoincidencia(str, Enum):
    ALIAS = "alias"
    SIMILITUD = "similitud"
    NINGUNO = "ninguno"


@dataclass(frozen=True, slots=True)
class PalabraOCR:
    """Palabra reconocida con su posición (píxeles) y confianza (0-100)."""

    texto: str
    x: int
    y: int
    ancho: int
    alto: int
    confianza: float


@dataclass(frozen=True, slots=True)
class LineaOCR:
    """Renglón de texto reconstruido a partir de palabras."""

    texto: str
    confianza: float


@dataclass(frozen=True, slots=True)
class LineaDetectada:
    """Renglón interpretado como `cantidad + producto`."""

    texto_ocr: str
    cantidad: float
    confianza: float


@dataclass(frozen=True, slots=True)
class Coincidencia:
    """Resultado de cruzar un texto OCR con el catálogo."""

    producto: str | None
    similitud: float
    origen: OrigenCoincidencia

    @property
    def encontrada(self) -> bool:
        return self.producto is not None


@dataclass(frozen=True, slots=True)
class LineaPropuesta:
    """Lo que el sistema propone al usuario para revisión."""

    texto_ocr: str
    cantidad: float
    confianza_ocr: float
    coincidencia: Coincidencia


@dataclass(frozen=True, slots=True)
class LineaConfirmada:
    """Lo que el usuario aprobó (o agregó a mano). `texto_ocr` vacío = captura manual."""

    texto_ocr: str
    producto: str
    cantidad: float


@dataclass(frozen=True, slots=True)
class ItemInventario:
    producto: str
    stock: float
    ultima_actualizacion: datetime | None


@dataclass(frozen=True, slots=True)
class RegistroHistorial:
    fecha: datetime
    texto_ocr: str
    producto: str
    cantidad: float


@dataclass(frozen=True, slots=True)
class ResumenConfirmacion:
    lineas: int
    unidades: float
    alias_guardados: int
