"""Normalización de texto (función pura)."""
from __future__ import annotations

import re
import unicodedata

_NO_ALFANUMERICO = re.compile(r"[^A-Z0-9]+")


def normalizar(texto: str) -> str:
    """MAYÚSCULAS, sin tildes ni signos, espacios colapsados.

    >>> normalizar("  Arroz  Diana 500g. ")
    'ARROZ DIANA 500G'
    """
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return _NO_ALFANUMERICO.sub(" ", sin_tildes.upper()).strip()
