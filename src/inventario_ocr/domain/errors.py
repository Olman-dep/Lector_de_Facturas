"""Errores del dominio/aplicación. Los adaptadores traducen sus fallas técnicas a estos."""


class ErrorDominio(Exception):
    """Base: mensajes pensados para mostrarse al usuario."""


class ImagenInvalidaError(ErrorDominio):
    pass


class MotorOCRNoDisponibleError(ErrorDominio):
    pass


class ArchivoBloqueadoError(ErrorDominio):
    pass


class ProductoDesconocidoError(ErrorDominio):
    pass


class LineaInvalidaError(ErrorDominio):
    pass
