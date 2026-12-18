"""Errores de negocio. Las capas externas solo necesitan capturar ErrorDominio."""
from __future__ import annotations


class ErrorDominio(Exception):
    """Base de todos los errores de negocio."""


class ValorInvalido(ErrorDominio):
    pass


class FotoIlegible(ErrorDominio):
    pass


class FacturaNoEncontrada(ErrorDominio):
    pass


class FacturaDuplicada(ErrorDominio):
    pass


class EstadoFacturaInvalido(ErrorDominio):
    pass


class ExistenciaInsuficiente(ErrorDominio):
    def __init__(self, producto: str, disponible: float, requerido: float) -> None:
        self.producto = producto
        self.disponible = disponible
        self.requerido = requerido
        super().__init__(
            f"No hay existencia suficiente de '{producto}': hay {disponible:g} y se intenta restar {requerido:g}."
        )
