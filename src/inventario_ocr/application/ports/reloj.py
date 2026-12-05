from __future__ import annotations

from datetime import datetime
from typing import Protocol


class Reloj(Protocol):
    def ahora(self) -> datetime: ...
