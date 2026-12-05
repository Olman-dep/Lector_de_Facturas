from inventario_ocr.domain.lineas import agrupar_en_lineas
from inventario_ocr.domain.models import PalabraOCR
from inventario_ocr.domain.texto import normalizar


def w(t, x, y, conf=90, alto=20):
    return PalabraOCR(t, x, y, 40, alto, conf)


def test_normalizar():
    assert normalizar("  Azúcar  Manuelita 1kg. ") == "AZUCAR MANUELITA 1KG"


def test_agrupa_por_renglon_y_ordena_por_x():
    palabras = [w("DIANA", 100, 12), w("2", 0, 10), w("ARROZ", 50, 11), w("3", 0, 60), w("LECHE", 50, 62)]
    lineas = agrupar_en_lineas(palabras)
    assert [l.texto for l in lineas] == ["2 ARROZ DIANA", "3 LECHE"]


def test_descarta_palabras_vacias_o_sin_confianza():
    assert agrupar_en_lineas([w(" ", 0, 0), w("X", 0, 0, conf=-1)]) == []
    assert agrupar_en_lineas([]) == []
