from __future__ import annotations

from datetime import datetime


class RelojSistema:
    def ahora(self) -> datetime:
        return datetime.now().replace(microsecond=0)
