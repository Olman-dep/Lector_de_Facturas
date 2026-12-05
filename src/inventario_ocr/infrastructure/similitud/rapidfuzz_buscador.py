from __future__ import annotations

from collections.abc import Callable, Sequence

from rapidfuzz import fuzz, process

from inventario_ocr.domain.texto import normalizar


class BuscadorRapidFuzz:
    def __init__(self, scorer: Callable[..., float] = fuzz.WRatio) -> None:
        self._scorer = scorer

    def mejor(self, texto: str, candidatos: Sequence[str]) -> tuple[str, float] | None:
        if not candidatos:
            return None
        encontrado = process.extractOne(
            texto, candidatos, scorer=self._scorer, processor=normalizar
        )
        if encontrado is None:
            return None
        candidato, puntaje, _ = encontrado
        return candidato, float(puntaje)
