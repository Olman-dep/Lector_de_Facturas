"""Puertos: contratos (interfaces) que la infraestructura implementa.

Cada adaptador hereda del puerto que implementa. Si falta un método,
Python se queja al instanciarlo. Los adaptadores traducen los errores de
sus librerías a ErrorDominio.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping, Sequence
from types import TracebackType

from inventario_ocr.application.intercambio import LineaInterpretada, LineaLeida
from inventario_ocr.domain.factura import Factura
from inventario_ocr.domain.inventario import Existencia, MovimientoInventario
from inventario_ocr.domain.producto import (
    AliasProducto,
    Producto,
    SugerenciaDeProducto,
)
from inventario_ocr.domain.valores import Cantidad


class LectorOcr(ABC):
    @abstractmethod
    def leer(self, imagen: bytes) -> list[LineaLeida]:
        """Devuelve los renglones con su confianza. Lanza FotoIlegible."""


class ParserFactura(ABC):
    @abstractmethod
    def interpretar(self, lineas: Sequence[LineaLeida]) -> list[LineaInterpretada]:
        """Separa descripción y cantidad de cada renglón."""


class EmparejadorProductos(ABC):
    @abstractmethod
    def sugerir(self, descripcion: str) -> SugerenciaDeProducto:
        """Usa catálogo y alias aprendidos. Sin coincidencia: producto None."""


class RepositorioFacturas(ABC):
    @abstractmethod
    def guardar(self, factura: Factura) -> Factura:
        """Inserta o actualiza. Devuelve la factura con su id asignado."""

    @abstractmethod
    def obtener(self, factura_id: int) -> Factura:
        """Lanza ErrorDominio (factura no encontrada) si no existe."""

    @abstractmethod
    def listar(
        self, limite: int | None = None, desplazamiento: int = 0
    ) -> list[Factura]:
        """Más recientes primero."""

    @abstractmethod
    def existe_confirmada_con_huella(self, huella: str) -> bool: ...


class RepositorioProductos(ABC):
    @abstractmethod
    def catalogo(self) -> list[Producto]: ...

    @abstractmethod
    def alias(self) -> list[AliasProducto]: ...

    @abstractmethod
    def guardar_alias(self, alias: AliasProducto) -> None: ...


class RepositorioMovimientos(ABC):
    @abstractmethod
    def agregar(self, movimientos: Sequence[MovimientoInventario]) -> None: ...

    @abstractmethod
    def existencia_de(
        self, productos: Sequence[Producto]
    ) -> Mapping[Producto, Cantidad]:
        """Existencia actual (suma de movimientos). Sin movimientos: cero."""

    @abstractmethod
    def existencias_actuales(self) -> list[Existencia]: ...


class UnidadDeTrabajo(ABC):
    """Transacción que agrupa los tres repositorios.

    Uso: `with fabrica() as uow: ...; uow.confirmar()`.
    Si se sale del bloque sin llamar a `confirmar()` (o con excepción),
    se revierte todo.
    """

    @property
    @abstractmethod
    def facturas(self) -> RepositorioFacturas: ...

    @property
    @abstractmethod
    def productos(self) -> RepositorioProductos: ...

    @property
    @abstractmethod
    def movimientos(self) -> RepositorioMovimientos: ...

    @abstractmethod
    def __enter__(self) -> UnidadDeTrabajo: ...

    @abstractmethod
    def __exit__(
        self,
        tipo: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None: ...

    @abstractmethod
    def confirmar(self) -> None: ...


FabricaUnidadDeTrabajo = Callable[[], UnidadDeTrabajo]