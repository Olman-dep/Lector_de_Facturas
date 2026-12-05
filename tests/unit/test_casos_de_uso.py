from datetime import datetime

import pytest

from inventario_ocr.application.services.emparejador import EmparejadorCatalogo
from inventario_ocr.application.use_cases.confirmar_entrada import ConfirmarEntrada
from inventario_ocr.application.use_cases.procesar_factura import ProcesarFactura
from inventario_ocr.domain.errors import LineaInvalidaError, ProductoDesconocidoError
from inventario_ocr.domain.models import LineaConfirmada, LineaDetectada, OrigenCoincidencia, PalabraOCR
from inventario_ocr.infrastructure.parsing.parser_regex import ParserRegex
from inventario_ocr.infrastructure.similitud.rapidfuzz_buscador import BuscadorRapidFuzz

CATALOGO = ["Arroz Diana 500g", "Arroz Diana 1kg", "Leche Alquería 1L"]


class Reloj:
    def ahora(self):
        return datetime(2025, 1, 1, 10, 0)


# ---------- dobles de prueba en memoria (los puertos son Protocols) ----------
class RepoInv:
    def __init__(self, stock): self.stock = stock
    def sumar_stock(self, p, c, f):
        if p not in self.stock: raise ProductoDesconocidoError(p)
        self.stock[p] += c


class RepoHist:
    def __init__(self): self.filas = []
    def agregar(self, r): self.filas.append(r)


class RepoAlias:
    def __init__(self): self.datos = {}
    def guardar(self, t, p):
        cambio = self.datos.get(t) != p
        self.datos[t] = p
        return cambio


class UoW:
    def __init__(self): self.stock = {p: 0 for p in CATALOGO}; self.hist = RepoHist(); self.al = RepoAlias(); self.confirmado = False
    def __call__(self):
        self.inventario, self.historial, self.alias = RepoInv(self.stock), self.hist, self.al
        return self
    def __enter__(self): return self
    def __exit__(self, *a): return None
    def commit(self): self.confirmado = True


def caso_confirmar():
    uow = UoW()
    return uow, ConfirmarEntrada(uow, Reloj())


def test_confirmar_suma_stock_historial_y_alias():
    uow, caso = caso_confirmar()
    r = caso.ejecutar([LineaConfirmada("ARR DIANA 500G", "Arroz Diana 500g", 3), LineaConfirmada("", "Leche Alquería 1L", 2)])
    assert uow.confirmado
    assert uow.stock["Arroz Diana 500g"] == 3 and uow.stock["Leche Alquería 1L"] == 2
    assert uow.hist.filas[1].texto_ocr == "(manual)"
    assert uow.al.datos == {"ARR DIANA 500G": "Arroz Diana 500g"}  # la captura manual no crea alias
    assert (r.lineas, r.unidades, r.alias_guardados) == (2, 5, 1)


@pytest.mark.parametrize("linea", [LineaConfirmada("x", "", 1), LineaConfirmada("x", "Arroz Diana 500g", 0)])
def test_confirmar_rechaza_lineas_invalidas_sin_escribir(linea):
    uow, caso = caso_confirmar()
    with pytest.raises(LineaInvalidaError):
        caso.ejecutar([linea])
    assert not uow.confirmado


def test_confirmar_no_hace_commit_si_un_producto_no_existe():
    uow, caso = caso_confirmar()
    with pytest.raises(ProductoDesconocidoError):
        caso.ejecutar([LineaConfirmada("a", "Arroz Diana 500g", 1), LineaConfirmada("b", "Inexistente", 1)])
    assert not uow.confirmado


def test_emparejador_prioriza_alias_y_respeta_umbral():
    e = EmparejadorCatalogo(BuscadorRapidFuzz(), umbral=70)
    c = e.emparejar("ARR DIANA 500G", CATALOGO, {"arr diana 500g": "Arroz Diana 1kg"})
    assert (c.producto, c.similitud, c.origen) == ("Arroz Diana 1kg", 100.0, OrigenCoincidencia.ALIAS)
    assert e.emparejar("ARROZ DIANA 500G", CATALOGO, {}).producto == "Arroz Diana 500g"
    sin = e.emparejar("DETERGENTE XYZ", CATALOGO, {})
    assert sin.producto is None and sin.origen == OrigenCoincidencia.NINGUNO


def test_procesar_factura_orquesta_los_puertos():
    class Pre:  procesar = staticmethod(lambda b: b)
    class Ocr:
        def extraer_palabras(self, img):
            return [PalabraOCR("2", 0, 10, 10, 20, 90), PalabraOCR("ARROZ", 20, 10, 40, 20, 90),
                    PalabraOCR("DIANA", 70, 10, 40, 20, 90), PalabraOCR("500G", 120, 10, 40, 20, 90)]
    class Cat:
        def productos(self): return CATALOGO
        def alias(self): return {}
    caso = ProcesarFactura(Pre(), Ocr(), ParserRegex(), Cat(), EmparejadorCatalogo(BuscadorRapidFuzz()))
    r = caso.ejecutar(b"img")
    assert len(r.lineas) == 1 and r.lineas[0].cantidad == 2
    assert r.lineas[0].coincidencia.producto == "Arroz Diana 500g"
    assert r.catalogo == CATALOGO
