"""Raíz de composición: único lugar que conoce las implementaciones concretas."""
from __future__ import annotations

from dataclasses import dataclass

from inventario_ocr.application.services.emparejador import EmparejadorCatalogo
from inventario_ocr.application.use_cases.confirmar_entrada import ConfirmarEntrada
from inventario_ocr.application.use_cases.consultar_inventario import ConsultarInventario
from inventario_ocr.application.use_cases.procesar_factura import ProcesarFactura
from inventario_ocr.infrastructure.config import Configuracion
from inventario_ocr.infrastructure.imagen.opencv_preprocesador import PreprocesadorOpenCV
from inventario_ocr.infrastructure.ocr.tesseract_motor import MotorTesseract
from inventario_ocr.infrastructure.parsing.parser_regex import ParserRegex
from inventario_ocr.infrastructure.persistencia.repositorios_excel import (
    LectorExcel,
    UnidadDeTrabajoExcel,
)
from inventario_ocr.infrastructure.reloj import RelojSistema
from inventario_ocr.infrastructure.similitud.rapidfuzz_buscador import BuscadorRapidFuzz


@dataclass(frozen=True, slots=True)
class Contenedor:
    procesar_factura: ProcesarFactura
    confirmar_entrada: ConfirmarEntrada
    consultar_inventario: ConsultarInventario


def construir_contenedor(config: Configuracion | None = None) -> Contenedor:
    cfg = config or Configuracion.desde_entorno()
    lector = LectorExcel(cfg.ruta_excel)

    procesar = ProcesarFactura(
        preprocesador=PreprocesadorOpenCV(),
        motor_ocr=MotorTesseract(cfg.idioma_ocr, cfg.tesseract_psm, cfg.tesseract_cmd),
        parser=ParserRegex(),
        catalogo=lector,
        emparejador=EmparejadorCatalogo(BuscadorRapidFuzz(), cfg.umbral_similitud),
    )
    confirmar = ConfirmarEntrada(
        fabrica_uow=lambda: UnidadDeTrabajoExcel(cfg.ruta_excel),
        reloj=RelojSistema(),
    )
    return Contenedor(procesar, confirmar, ConsultarInventario(lector))
