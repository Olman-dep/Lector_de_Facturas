from __future__ import annotations

from dataclasses import dataclass

from inventario_ocr.application.ports.catalogo import LectorCatalogo
from inventario_ocr.application.ports.imagen import PreprocesadorImagen
from inventario_ocr.application.ports.ocr import MotorOCR
from inventario_ocr.application.ports.parser import ParserFactura
from inventario_ocr.application.services.emparejador import EmparejadorCatalogo
from inventario_ocr.domain.lineas import agrupar_en_lineas
from inventario_ocr.domain.models import LineaPropuesta


@dataclass(frozen=True, slots=True)
class ResultadoProcesamiento:
    lineas: list[LineaPropuesta]
    catalogo: list[str]


class ProcesarFactura:
    """Foto -> propuesta de líneas para revisión. No modifica ningún dato."""

    def __init__(
        self,
        preprocesador: PreprocesadorImagen,
        motor_ocr: MotorOCR,
        parser: ParserFactura,
        catalogo: LectorCatalogo,
        emparejador: EmparejadorCatalogo,
    ) -> None:
        self._preprocesador = preprocesador
        self._motor_ocr = motor_ocr
        self._parser = parser
        self._catalogo = catalogo
        self._emparejador = emparejador

    def ejecutar(self, imagen: bytes) -> ResultadoProcesamiento:
        limpia = self._preprocesador.procesar(imagen)
        palabras = self._motor_ocr.extraer_palabras(limpia)
        detectadas = self._parser.parsear(agrupar_en_lineas(palabras))

        productos = self._catalogo.productos()
        alias = self._catalogo.alias()

        propuestas = [
            LineaPropuesta(
                texto_ocr=d.texto_ocr,
                cantidad=d.cantidad,
                confianza_ocr=d.confianza,
                coincidencia=self._emparejador.emparejar(d.texto_ocr, productos, alias),
            )
            for d in detectadas
        ]
        return ResultadoProcesamiento(lineas=propuestas, catalogo=productos)
