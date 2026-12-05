import pytest

from inventario_ocr.domain.models import LineaOCR
from inventario_ocr.infrastructure.parsing.parser_regex import ParserRegex


def parsear(*textos):
    return [(d.cantidad, d.texto_ocr) for d in ParserRegex().parsear([LineaOCR(t, 80) for t in textos])]


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("2 ARROZ DIANA 500G", (2, "ARROZ DIANA 500G")),
        ("3 x LECHE ALQUERIA 1L", (3, "LECHE ALQUERIA 1L")),
        ("ARR DIANA 500G 4", (4, "ARR DIANA 500G")),
        ("ARR DIANA 500G x5 UND", (5, "ARR DIANA 500G")),
        ("12 PANELA REDONDA $ 24.500", (12, "PANELA REDONDA")),
        ("PANELA REDONDA 6 12.400", (6, "PANELA REDONDA")),
    ],
)
def test_formatos_de_linea(texto, esperado):
    assert parsear(texto) == [esperado]


@pytest.mark.parametrize(
    "texto",
    ["TOTAL 25.000", "NIT 900.123.456", "FACTURA 1234", "Fecha 12/03/2025", "IVA 19%", "ab", "1500 ARROZ"],
)
def test_ignora_encabezados_totales_y_ruido(texto):
    assert parsear(texto) == []
