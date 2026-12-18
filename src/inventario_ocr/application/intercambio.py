"""Objetos de intercambio entre casos de uso, puertos y UI.

No son entidades del domain: son estructuras simples para cruzar fronteras.
"""
from __future__ import annotations

from dataclasses import dataclass

from inventario_ocr.domain.factura import FotoFactura, LineaFactura
from inventario_ocr.domain.producto import Producto
from inventario_ocr.domain.inventario import Existencia
from inventario_ocr.domain.valores import Cantidad, ConfianzaLectura


# --- Salida/entrada de los puertos de lectura -------------------------------

@dataclass(frozen=True, slots=True)
class LineaLeida:
    """Un renglón tal como lo devolvió el OCR."""

    texto: str
    confianza: ConfianzaLectura


@dataclass(frozen=True, slots=True)
class LineaInterpretada:
    """Un renglón separado en descripción y cantidad. Sin sugerencia aún."""

    texto_leido: str
    confianza: ConfianzaLectura
    descripcion: str
    cantidad_leida: Cantidad | None


# --- Entradas de casos de uso -----------------------------------------------

@dataclass(frozen=True, slots=True)
class AjusteSolicitado:
    """Variación manual de stock: positiva suma, negativa resta."""

    producto: Producto
    variacion: int


# --- Salidas de casos de uso -------------------------------------------------

@dataclass(frozen=True, slots=True)
class PropuestaFactura:
    """Resultado de ProcesarFactura. No está persistida."""

    foto: FotoFactura
    lineas: tuple[LineaFactura, ...]
    catalogo: tuple[Producto, ...]

    @property
    def sin_renglones(self) -> bool:
        return not self.lineas


@dataclass(frozen=True, slots=True)
class ResumenConfirmacion:
    factura_id: int
    lineas_incluidas: int
    unidades: int
    alias_nuevos: int


@dataclass(frozen=True, slots=True)
class ResumenCorreccion:
    factura_id: int
    movimientos_generados: int
    productos_afectados: int


@dataclass(frozen=True, slots=True)
class ResumenAjuste:
    movimientos_generados: int
    productos_afectados: int


@dataclass(frozen=True, slots=True)
class InventarioConsultado:
    existencias: tuple[Existencia, ...]
    catalogo: tuple[Producto, ...]