"""Acceso de bajo nivel al libro Excel: esquema, apertura y guardado atómico."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

from openpyxl import Workbook, load_workbook

from inventario_ocr.domain.errors import ArchivoBloqueadoError

HOJA_INVENTARIO = "Inventario"
HOJA_HISTORIAL = "Historial"
HOJA_ALIAS = "Alias"

ENCABEZADOS = {
    HOJA_INVENTARIO: ("Producto", "Stock", "Ultima_Actualizacion"),
    HOJA_HISTORIAL: ("Fecha", "Texto_OCR", "Producto_Asignado", "Cantidad_Sumada"),
    HOJA_ALIAS: ("Texto_OCR", "Producto"),
}
FORMATO_FECHA = "yyyy-mm-dd hh:mm"
_MENSAJE_BLOQUEO = (
    "No se pudo escribir '{ruta}'. Cierra el archivo en Excel y vuelve a intentarlo."
)


def crear_libro_vacio() -> Workbook:
    libro = Workbook()
    libro.remove(libro.active)
    for nombre, columnas in ENCABEZADOS.items():
        libro.create_sheet(nombre).append(columnas)
    return libro


def abrir_libro(ruta: Path, solo_lectura: bool = False) -> Workbook:
    """Abre el libro; si no existe, devuelve uno vacío con el esquema (se crea al guardar)."""
    if not ruta.exists():
        return crear_libro_vacio()
    try:
        libro = load_workbook(ruta, read_only=solo_lectura, data_only=True)
    except PermissionError as exc:
        raise ArchivoBloqueadoError(_MENSAJE_BLOQUEO.format(ruta=ruta)) from exc
    for nombre, columnas in ENCABEZADOS.items():
        if nombre not in libro.sheetnames:
            if solo_lectura:
                continue
            libro.create_sheet(nombre).append(columnas)
    return libro


def guardar_libro(libro: Workbook, ruta: Path) -> None:
    """Guarda en un temporal y reemplaza: nunca deja el archivo a medias."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporal = tempfile.mkstemp(suffix=".xlsx", dir=ruta.parent)
    os.close(descriptor)
    try:
        libro.save(temporal)
        os.replace(temporal, ruta)
    except PermissionError as exc:
        raise ArchivoBloqueadoError(_MENSAJE_BLOQUEO.format(ruta=ruta)) from exc
    finally:
        if os.path.exists(temporal):
            os.remove(temporal)


def filas_de_datos(hoja) -> list[tuple]:
    """Filas sin encabezado ni filas totalmente vacías."""
    filas = list(hoja.iter_rows(min_row=2, values_only=True))
    return [f for f in filas if any(c not in (None, "") for c in f)]
