from __future__ import annotations

from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, List, Tuple

import pandas as pd

from alerting.alerts.models import Alert


@dataclass
class TimeBucketCounter:
    """
    Maintains counts per time bucket and the rolling total for a sliding window.
    Uses deque for efficient eviction of old buckets.
    """
    window_size: int  # in buckets
    buckets: Deque[Tuple[int, int]]
    total: int = 0

    def __init__(self, window_size: int) -> None:
        self.window_size = window_size
        self.buckets = deque()
        self.total = 0

    def add(self, bucket: int, count: int) -> None:
        # Keep buckets sorted by bucket time (assumes incoming are mostly in order)
        if self.buckets and bucket < self.buckets[-1][0]:
            # Out-of-order bucket: insert by rebuilding small deque (rare)
            items = list(self.buckets)
            items.append((bucket, count))
            items.sort(key=lambda x: x[0])
            self.buckets = deque(items)
            self._recompute_total()
            return

        if self.buckets and self.buckets[-1][0] == bucket:
            b, c = self.buckets.pop()
            self.buckets.append((b, c + count))
        else:
            self.buckets.append((bucket, count))
        self.total += count

    def expire(self, current_bucket: int) -> None:
        min_bucket = current_bucket - (self.window_size - 1)
        while self.buckets and self.buckets[0][0] < min_bucket:
            _, c = self.buckets.popleft()
            self.total -= c

    def _recompute_total(self) -> None:
        self.total = sum(c for _, c in self.buckets)


class Rule(ABC):
    name: str

    @abstractmethod
    def process(self, df_fatal: pd.DataFrame) -> List[Alert]:
        raise NotImplementedError
