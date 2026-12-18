"""Factura: la foto, lo que se leyó de ella y lo que la persona confirmó."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from inventario_ocr.domain.errors import EstadoFacturaInvalido, ValorInvalido
from inventario_ocr.domain.inventario import MovimientoInventario, OrigenMovimiento
from inventario_ocr.domain.producto import AliasProducto, Producto, SugerenciaDeProducto
from inventario_ocr.domain.valores import Cantidad, ConfianzaLectura, Similitud


class EstadoFactura(str, Enum):
    PENDIENTE = "pendiente"      # leída, aún sin revisar
    CONFIRMADA = "confirmada"    # revisada; ya movió el inventario
    CORREGIDA = "corregida"      # confirmada y luego modificada


@dataclass(frozen=True, slots=True)
class FotoFactura:
    contenido: bytes

    def __post_init__(self) -> None:
        if not self.contenido:
            raise ValorInvalido("La foto está vacía.")

    @property
    def huella(self) -> str:
        """Identifica la foto para detectar facturas repetidas."""
        return hashlib.sha256(self.contenido).hexdigest()


@dataclass(slots=True)
class LineaFactura:
    """Un renglón de la factura.

    Lo leído (texto_leido, descripcion, cantidad_leida) nunca se sobrescribe;
    lo confirmado (producto, cantidad, incluida) es lo que edita la persona.
    """

    texto_leido: str
    confianza_lectura: ConfianzaLectura
    descripcion: str
    cantidad_leida: Cantidad
    sugerencia: SugerenciaDeProducto
    producto: Producto | None
    cantidad: Cantidad | None
    incluida: bool

    @classmethod
    def desde_lectura(
        cls,
        texto_leido: str,
        confianza_lectura: ConfianzaLectura,
        descripcion: str,
        cantidad_leida: Cantidad,
        sugerencia: SugerenciaDeProducto,
    ) -> "LineaFactura":
        return cls(
            texto_leido=texto_leido,
            confianza_lectura=confianza_lectura,
            descripcion=descripcion,
            cantidad_leida=cantidad_leida,
            sugerencia=sugerencia,
            producto=sugerencia.producto,
            cantidad=cantidad_leida,
            incluida=sugerencia.hay_sugerencia,
        )

    @classmethod
    def agregada_a_mano(cls, producto: Producto, cantidad: Cantidad) -> "LineaFactura":
        return cls(
            texto_leido="",
            confianza_lectura=ConfianzaLectura(0),
            descripcion="",
            cantidad_leida=Cantidad(0),
            sugerencia=SugerenciaDeProducto(None, Similitud(0)),
            producto=producto,
            cantidad=cantidad,
            incluida=True,
        )

    def confirmar(self, producto: Producto | None, cantidad: Cantidad | None, incluida: bool) -> None:
        self.producto = producto
        self.cantidad = cantidad
        self.incluida = incluida

    @property
    def mueve_inventario(self) -> bool:
        return (
            self.incluida
            and self.producto is not None
            and self.cantidad is not None
            and not self.cantidad.es_cero
        )

    def alias_nuevo(self) -> AliasProducto | None:
        """Si la persona cambió la sugerencia, el sistema aprende cómo se escribe ese producto."""
        if self.mueve_inventario and self.descripcion and self.producto != self.sugerencia.producto:
            return AliasProducto(self.descripcion, self.producto)  # type: ignore[arg-type]
        return None


@dataclass(slots=True)
class Factura:
    id: str
    registrada_el: datetime
    foto: FotoFactura
    lineas: list[LineaFactura]
    estado: EstadoFactura = EstadoFactura.PENDIENTE

    @classmethod
    def nueva(cls, foto: FotoFactura, lineas: list[LineaFactura]) -> "Factura":
        return cls(uuid4().hex, datetime.now(timezone.utc), foto, lineas)

    def confirmar(self, lineas: list[LineaFactura]) -> None:
        if self.estado is not EstadoFactura.PENDIENTE:
            raise EstadoFacturaInvalido("Solo una factura pendiente puede confirmarse.")
        self.lineas = lineas
        self.estado = EstadoFactura.CONFIRMADA

    def corregir(self, lineas: list[LineaFactura]) -> None:
        if self.estado is EstadoFactura.PENDIENTE:
            raise EstadoFacturaInvalido("Solo se puede corregir una factura ya confirmada.")
        self.lineas = lineas
        self.estado = EstadoFactura.CORREGIDA

    def movimientos_de_inventario(self) -> list[MovimientoInventario]:
        """Efecto actual de la factura sobre el inventario, agrupado por producto."""
        por_producto: dict[Producto, float] = {}
        for linea in self.lineas:
            if linea.mueve_inventario:
                por_producto[linea.producto] = por_producto.get(linea.producto, 0.0) + linea.cantidad.valor  # type: ignore[index,union-attr]
        return [
            MovimientoInventario(producto, variacion, OrigenMovimiento.FACTURA, self.registrada_el, self.id)
            for producto, variacion in por_producto.items()
        ]
