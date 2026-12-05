from __future__ import annotations

from typing import Protocol, Sequence


class BuscadorSimilitud(Protocol):
    def mejor(self, texto: str, candidatos: Sequence[str]) -> tuple[str, float] | None:
        """Devuelve (candidato, similitud 0-100) o None si no hay candidatos."""
        ...
