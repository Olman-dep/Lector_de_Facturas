"""Extremo a extremo con Tesseract real. Se omite si no está instalado."""
import io
import shutil

import pytest
from PIL import Image, ImageDraw, ImageFont

from inventario_ocr.composicion import construir_contenedor
from inventario_ocr.infrastructure.config import Configuracion
from inventario_ocr.infrastructure.persistencia.libro_excel import crear_libro_vacio, guardar_libro

pytestmark = pytest.mark.skipif(shutil.which("tesseract") is None, reason="Tesseract no instalado")


def _imagen_factura() -> bytes:
    try:
        fuente = ImageFont.truetype("DejaVuSansMono.ttf", 34)
    except OSError:
        fuente = ImageFont.load_default(size=34)
    img = Image.new("RGB", (900, 330), "white")
    d = ImageDraw.Draw(img)
    for i, linea in enumerate(["FACTURA 0042", "2 ARROZ DIANA 500G", "3 LECHE ALQUERIA 1L", "TOTAL 25.000"]):
        d.text((30, 20 + i * 70), linea, fill="black", font=fuente)
    salida = io.BytesIO()
    img.save(salida, "PNG")
    return salida.getvalue()


def test_foto_a_propuesta(tmp_path):
    libro = crear_libro_vacio()
    libro["Inventario"].append(("Arroz Diana 500g", 0, None))
    libro["Inventario"].append(("Leche Alquería 1L", 0, None))
    ruta = tmp_path / "inv.xlsx"
    guardar_libro(libro, ruta)

    idiomas = __import__("pytesseract").get_languages()
    cfg = Configuracion(ruta_excel=ruta, idioma_ocr="spa" if "spa" in idiomas else "eng")
    resultado = construir_contenedor(cfg).procesar_factura.ejecutar(_imagen_factura())

    por_producto = {l.coincidencia.producto: l.cantidad for l in resultado.lineas}
    assert por_producto.get("Arroz Diana 500g") == 2
    assert por_producto.get("Leche Alquería 1L") == 3
