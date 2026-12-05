from datetime import datetime

import pytest

from inventario_ocr.application.use_cases.confirmar_entrada import ConfirmarEntrada
from inventario_ocr.domain.errors import ProductoDesconocidoError
from inventario_ocr.domain.models import LineaConfirmada
from inventario_ocr.infrastructure.persistencia.libro_excel import crear_libro_vacio, guardar_libro
from inventario_ocr.infrastructure.persistencia.repositorios_excel import LectorExcel, UnidadDeTrabajoExcel

AHORA = datetime(2025, 5, 1, 9, 30)


class Reloj:
    def ahora(self): return AHORA


@pytest.fixture
def ruta(tmp_path):
    libro = crear_libro_vacio()
    libro["Inventario"].append(("Arroz Diana 500g", 5, None))
    libro["Inventario"].append(("Leche Alquería 1L", 1, None))
    p = tmp_path / "inv.xlsx"
    guardar_libro(libro, p)
    return p


def test_ciclo_completo_confirmar_y_leer(ruta):
    caso = ConfirmarEntrada(lambda: UnidadDeTrabajoExcel(ruta), Reloj())
    caso.ejecutar([LineaConfirmada("ARR DIANA 500G", "Arroz Diana 500g", 3)])
    caso.ejecutar([LineaConfirmada("arr  diana 500g", "Arroz Diana 500g", 1)])  # mismo alias normalizado

    lector = LectorExcel(ruta)
    stock = {i.producto: i for i in lector.listar()}
    assert stock["Arroz Diana 500g"].stock == 9
    assert stock["Arroz Diana 500g"].ultima_actualizacion == AHORA
    assert stock["Leche Alquería 1L"].stock == 1
    assert lector.alias() == {"ARR DIANA 500G": "Arroz Diana 500g"}
    assert lector.productos() == ["Arroz Diana 500g", "Leche Alquería 1L"]


def test_un_fallo_no_modifica_el_archivo(ruta):
    caso = ConfirmarEntrada(lambda: UnidadDeTrabajoExcel(ruta), Reloj())
    with pytest.raises(ProductoDesconocidoError):
        caso.ejecutar([LineaConfirmada("a", "Arroz Diana 500g", 10), LineaConfirmada("b", "No existe", 1)])
    assert {i.producto: i.stock for i in LectorExcel(ruta).listar()}["Arroz Diana 500g"] == 5


def test_lector_con_archivo_inexistente_devuelve_vacio(tmp_path):
    lector = LectorExcel(tmp_path / "nada.xlsx")
    assert lector.productos() == [] and lector.alias() == {} and lector.listar() == []
