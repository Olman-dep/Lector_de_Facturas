"""Reconstrucción de renglones a partir de palabras con coordenadas (función pura)."""
from __future__ import annotations

import statistics
from collections.abc import Iterable

from .models import LineaOCR, PalabraOCR


def agrupar_en_lineas(
    palabras: Iterable[PalabraOCR], tolerancia: float = 0.6
) -> list[LineaOCR]:
    """Agrupa palabras que comparten renglón (centro vertical cercano).

    `tolerancia` es la fracción del alto mediano de palabra aceptada como
    desfase vertical dentro de un mismo renglón.
    """
    validas = [p for p in palabras if p.texto.strip() and p.confianza >= 0]
    if not validas:
        return []

    umbral = max(1.0, statistics.median(p.alto for p in validas) * tolerancia)
    ordenadas = sorted(validas, key=lambda p: p.y + p.alto / 2)

    grupos: list[list[PalabraOCR]] = []
    centros: list[list[float]] = []
    for palabra in ordenadas:
        centro = palabra.y + palabra.alto / 2
        if grupos and abs(centro - statistics.fmean(centros[-1])) <= umbral:
            grupos[-1].append(palabra)
            centros[-1].append(centro)
        else:
            grupos.append([palabra])
            centros.append([centro])

    lineas = []
    for grupo in grupos:
        grupo.sort(key=lambda p: p.x)
        lineas.append(
            LineaOCR(
                texto=" ".join(p.texto.strip() for p in grupo),
                confianza=statistics.fmean(p.confianza for p in grupo),
            )
        )
    return lineas
