from __future__ import annotations

from collections.abc import Sequence

from inventario_ocr.application.ports.persistencia import FabricaUnidadDeTrabajo
from inventario_ocr.application.ports.reloj import Reloj
from inventario_ocr.domain.errors import LineaInvalidaError
from inventario_ocr.domain.models import (
    LineaConfirmada,
    RegistroHistorial,
    ResumenConfirmacion,
)

TEXTO_MANUAL = "(manual)"


class ConfirmarEntrada:
    """Aplica al inventario las líneas aprobadas. Todo o nada."""

    def __init__(self, fabrica_uow: FabricaUnidadDeTrabajo, reloj: Reloj) -> None:
        self._fabrica_uow = fabrica_uow
        self._reloj = reloj

    def ejecutar(self, lineas: Sequence[LineaConfirmada]) -> ResumenConfirmacion:
        self._validar(lineas)
        fecha = self._reloj.ahora()
        alias_guardados = 0

        with self._fabrica_uow() as uow:
            for linea in lineas:
                uow.inventario.sumar_stock(linea.producto, linea.cantidad, fecha)
                uow.historial.agregar(
                    RegistroHistorial(
                        fecha=fecha,
                        texto_ocr=linea.texto_ocr or TEXTO_MANUAL,
                        producto=linea.producto,
                        cantidad=linea.cantidad,
                    )
                )
                if linea.texto_ocr.strip() and uow.alias.guardar(
                    linea.texto_ocr, linea.producto
                ):
                    alias_guardados += 1
            uow.commit()

        return ResumenConfirmacion(
            lineas=len(lineas),
            unidades=sum(l.cantidad for l in lineas),
            alias_guardados=alias_guardados,
        )

    @staticmethod
    def _validar(lineas: Sequence[LineaConfirmada]) -> None:
        if not lineas:
            raise LineaInvalidaError("No hay líneas para confirmar.")
        for n, linea in enumerate(lineas, start=1):
            if not linea.producto or not linea.producto.strip():
                raise LineaInvalidaError(f"Fila {n}: falta asignar un producto.")
            if linea.cantidad <= 0:
                raise LineaInvalidaError(f"Fila {n}: la cantidad debe ser mayor que cero.")
