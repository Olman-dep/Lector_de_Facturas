from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

from inventario_ocr.domain.models import LineaDetectada, LineaOCR
from inventario_ocr.domain.texto import normalizar

_LETRA = r"[A-Za-zÁÉÍÓÚÑáéíóúñ]"
_UNIDAD = r"(?:UND|UDS?|UNID|UNIDADES)"
_PRECIO = r"(?:\$\s*\d[\d.,]*|\d{1,3}(?:[.,]\d{3})+)"

# Cada patrón DEBE definir los grupos con nombre `cantidad` y `producto`.
# Se prueban en orden; gana el primero que coincida (OCP: agrega los tuyos).
PATRON_INICIO = re.compile(
    rf"^\s*(?P<cantidad>\d{{1,4}}(?:[.,]\d+)?)\s*(?:[xX*]|{_UNIDAD}\.?)?\s+"
    rf"(?P<producto>{_LETRA}.*?)(?:\s+{_PRECIO})?\s*$",
    re.IGNORECASE,
)
PATRON_FINAL = re.compile(
    rf"^\s*(?P<producto>{_LETRA}.*?)\s+(?:[xX*]\s*)?"
    rf"(?P<cantidad>\d{{1,4}}(?:[.,]\d+)?)\s*(?:{_UNIDAD}\.?)?(?:\s+{_PRECIO})?\s*$",
    re.IGNORECASE,
)

IGNORAR = (
    "TOTAL", "SUBTOTAL", "IVA", "NIT", "FACTURA", "FECHA", "CLIENTE", "DIRECCION",
    "TEL", "TELEFONO", "CAMBIO", "EFECTIVO", "DESCUENTO", "GRACIAS", "RESOLUCION",
    "CAJERO", "VENDEDOR", "PAGO", "REGIMEN", "DIAN", "CANTIDAD", "DESCRIPCION",
)


@dataclass(frozen=True, slots=True)
class ConfigParser:
    patrones: tuple[re.Pattern[str], ...] = (PATRON_INICIO, PATRON_FINAL)
    ignorar: tuple[str, ...] = IGNORAR
    cantidad_maxima: float = 999
    largo_minimo_producto: int = 3


class ParserRegex:
    """Extrae `cantidad + producto` de cada renglón usando expresiones regulares."""

    def __init__(self, config: ConfigParser | None = None) -> None:
        self._cfg = config or ConfigParser()
        self._ignoradas = frozenset(normalizar(p) for p in self._cfg.ignorar)

    def parsear(self, lineas: Sequence[LineaOCR]) -> list[LineaDetectada]:
        resultado = []
        for linea in lineas:
            if self._debe_ignorarse(linea.texto):
                continue
            detectada = self._interpretar(linea)
            if detectada is not None:
                resultado.append(detectada)
        return resultado

    def _debe_ignorarse(self, texto: str) -> bool:
        palabras = set(normalizar(texto).split())
        return not palabras.isdisjoint(self._ignoradas)

    def _interpretar(self, linea: LineaOCR) -> LineaDetectada | None:
        for patron in self._cfg.patrones:
            m = patron.match(linea.texto)
            if not m:
                continue
            producto = m.group("producto").strip()
            cantidad = _a_numero(m.group("cantidad"))
            if (
                len(producto) >= self._cfg.largo_minimo_producto
                and 0 < cantidad <= self._cfg.cantidad_maxima
            ):
                return LineaDetectada(producto, cantidad, linea.confianza)
        return None


def _a_numero(texto: str) -> float:
    valor = float(texto.replace(",", "."))
    return int(valor) if valor.is_integer() else valor
