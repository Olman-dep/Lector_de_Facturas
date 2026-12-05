from __future__ import annotations

from collections.abc import Mapping, Sequence

from inventario_ocr.application.ports.similitud import BuscadorSimilitud
from inventario_ocr.domain.models import Coincidencia, OrigenCoincidencia
from inventario_ocr.domain.texto import normalizar


class EmparejadorCatalogo:
    """Cruza un texto OCR con el catálogo: primero alias aprendidos, luego similitud."""

    def __init__(self, buscador: BuscadorSimilitud, umbral: float = 70.0) -> None:
        self._buscador = buscador
        self._umbral = umbral

    def emparejar(
        self, texto_ocr: str, catalogo: Sequence[str], alias: Mapping[str, str]
    ) -> Coincidencia:
        clave = normalizar(texto_ocr)
        catalogo_set = set(catalogo)

        for texto_alias, producto in alias.items():
            if normalizar(texto_alias) == clave and producto in catalogo_set:
                return Coincidencia(producto, 100.0, OrigenCoincidencia.ALIAS)

        resultado = self._buscador.mejor(texto_ocr, catalogo)
        if resultado is None:
            return Coincidencia(None, 0.0, OrigenCoincidencia.NINGUNO)

        producto, similitud = resultado
        if similitud >= self._umbral:
            return Coincidencia(producto, similitud, OrigenCoincidencia.SIMILITUD)
        return Coincidencia(None, similitud, OrigenCoincidencia.NINGUNO)
