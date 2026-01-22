from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class Alert:
    rule_name: str
    message: str
    event_ts: int
    context: Dict[str, Any]
