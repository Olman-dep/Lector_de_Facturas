"""Genera data/inventario.xlsx con productos de ejemplo. Uso: python scripts/crear_excel_ejemplo.py"""
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from openpyxl.styles import Font, PatternFill  # noqa: E402

from inventario_ocr.infrastructure.persistencia.libro_excel import (  # noqa: E402
    FORMATO_FECHA, HOJA_ALIAS, HOJA_INVENTARIO, crear_libro_vacio, guardar_libro,
)

PRODUCTOS = [
    ("Arroz Diana 500g", 20), ("Arroz Diana 1kg", 12), ("Aceite Gourmet 1L", 8),
    ("Azúcar Manuelita 1kg", 15), ("Leche Alquería 1L", 30), ("Panela Redonda", 10),
    ("Sal Refisal 500g", 18), ("Lentejas Zenú 500g", 9),
]
ALIAS = [("ARR DIANA 500G", "Arroz Diana 500g")]


def main(ruta: Path = RAIZ / "data" / "inventario.xlsx") -> None:
    libro = crear_libro_vacio()
    ahora = datetime.now().replace(microsecond=0)
    for nombre in (HOJA_INVENTARIO, "Historial", HOJA_ALIAS):
        for celda in libro[nombre][1]:
            celda.font = Font(name="Arial", bold=True, color="FFFFFF")
            celda.fill = PatternFill("solid", fgColor="305496")
    for producto, stock in PRODUCTOS:
        libro[HOJA_INVENTARIO].append((producto, stock, ahora))
        libro[HOJA_INVENTARIO].cell(libro[HOJA_INVENTARIO].max_row, 3).number_format = FORMATO_FECHA
    for fila in ALIAS:
        libro[HOJA_ALIAS].append(fila)
    for hoja, anchos in {HOJA_INVENTARIO: (30, 10, 22), "Historial": (20, 30, 30, 16), HOJA_ALIAS: (30, 30)}.items():
        for letra, ancho in zip("ABCD", anchos):
            libro[hoja].column_dimensions[letra].width = ancho
    guardar_libro(libro, ruta)
    print(f"Creado {ruta}")


if __name__ == "__main__":
    main()
