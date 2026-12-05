from inventario_ocr.ui.conversion import filas_a_lineas

NAN = float("nan")


def test_filtra_no_incluidas_y_limpia_nan():
    filas = [
        {"Incluir": True, "Texto OCR": "ARR", "Producto": "Arroz", "Cantidad": 2.0},
        {"Incluir": False, "Texto OCR": "X", "Producto": "Y", "Cantidad": 1},
        {"Incluir": True, "Texto OCR": NAN, "Producto": None, "Cantidad": NAN},
    ]
    a, b = filas_a_lineas(filas)
    assert (a.texto_ocr, a.producto, a.cantidad) == ("ARR", "Arroz", 2.0)
    assert (b.texto_ocr, b.producto, b.cantidad) == ("", "", 0.0)
