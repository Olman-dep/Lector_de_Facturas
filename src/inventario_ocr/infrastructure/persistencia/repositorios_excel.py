from __future__ import annotations

from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

from inventario_ocr.domain.errors import ProductoDesconocidoError
from inventario_ocr.domain.models import ItemInventario, RegistroHistorial
from inventario_ocr.domain.texto import normalizar

from .libro_excel import (
    FORMATO_FECHA,
    HOJA_ALIAS,
    HOJA_HISTORIAL,
    HOJA_INVENTARIO,
    abrir_libro,
    filas_de_datos,
    guardar_libro,
)


# ----------------------------- escritura -----------------------------
class RepositorioInventarioExcel:
    def __init__(self, libro: Workbook) -> None:
        self._hoja = libro[HOJA_INVENTARIO]

    def sumar_stock(self, producto: str, cantidad: float, fecha: datetime) -> None:
        for fila in self._hoja.iter_rows(min_row=2):
            if fila[0].value == producto:
                fila[1].value = (fila[1].value or 0) + cantidad
                fila[2].value = fecha
                fila[2].number_format = FORMATO_FECHA
                return
        raise ProductoDesconocidoError(f"El producto '{producto}' no existe en el inventario.")


class RepositorioHistorialExcel:
    def __init__(self, libro: Workbook) -> None:
        self._hoja = libro[HOJA_HISTORIAL]

    def agregar(self, registro: RegistroHistorial) -> None:
        self._hoja.append(
            (registro.fecha, registro.texto_ocr, registro.producto, registro.cantidad)
        )
        self._hoja.cell(row=self._hoja.max_row, column=1).number_format = FORMATO_FECHA


class RepositorioAliasExcel:
    def __init__(self, libro: Workbook) -> None:
        self._hoja = libro[HOJA_ALIAS]

    def guardar(self, texto_ocr: str, producto: str) -> bool:
        clave = normalizar(texto_ocr)
        for fila in self._hoja.iter_rows(min_row=2):
            if normalizar(str(fila[0].value or "")) == clave:
                if fila[1].value == producto:
                    return False
                fila[1].value = producto
                return True
        self._hoja.append((texto_ocr.strip(), producto))
        return True


class UnidadDeTrabajoExcel:
    """Carga el libro una vez; `commit()` lo guarda de forma atómica."""

    def __init__(self, ruta: Path) -> None:
        self._ruta = ruta
        self._libro: Workbook | None = None

    def __enter__(self) -> "UnidadDeTrabajoExcel":
        self._libro = abrir_libro(self._ruta)
        self.inventario = RepositorioInventarioExcel(self._libro)
        self.historial = RepositorioHistorialExcel(self._libro)
        self.alias = RepositorioAliasExcel(self._libro)
        return self

    def commit(self) -> None:
        assert self._libro is not None, "Usar dentro de `with`."
        guardar_libro(self._libro, self._ruta)

    def __exit__(self, *exc_info: object) -> None:
        if self._libro is not None:
            self._libro.close()
            self._libro = None


# ------------------------------ lectura ------------------------------
class LectorExcel:
    """Implementa LectorCatalogo y LectorInventario (solo lectura)."""

    def __init__(self, ruta: Path) -> None:
        self._ruta = ruta

    def productos(self) -> list[str]:
        return [str(f[0]) for f in self._filas(HOJA_INVENTARIO) if f[0]]

    def alias(self) -> dict[str, str]:
        return {str(f[0]): str(f[1]) for f in self._filas(HOJA_ALIAS) if f[0] and f[1]}

    def listar(self) -> list[ItemInventario]:
        return [
            ItemInventario(
                producto=str(f[0]),
                stock=float(f[1] or 0),
                ultima_actualizacion=f[2] if isinstance(f[2], datetime) else None,
            )
            for f in self._filas(HOJA_INVENTARIO)
            if f[0]
        ]

    def _filas(self, nombre_hoja: str) -> list[tuple]:
        libro = abrir_libro(self._ruta, solo_lectura=True)
        try:
            if nombre_hoja not in libro.sheetnames:
                return []
            return filas_de_datos(libro[nombre_hoja])
        finally:
            libro.close()
