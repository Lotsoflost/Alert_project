from __future__ import annotations

from typing import List, Optional

import pandas as pd

from alerting.alerts.models import Alert
from alerting.rules.base import Rule, TimeBucketCounter


class GlobalFatalErrors1MRule(Rule):
    name = "global_fatal_errors_gt_10_per_1m"

    def __init__(self, threshold: int = 10, cooldown_sec: int = 60) -> None:
        self.threshold = threshold
        self.cooldown_sec = cooldown_sec

        # 60 buckets of 1 second
        self.counter = TimeBucketCounter(window_size=60)
        self.last_alert_ts: Optional[int] = None

    def process(self, df_fatal: pd.DataFrame) -> List[Alert]:
        if df_fatal.empty:
            return []

        # group by second bucket
        counts = df_fatal.groupby("event_sec").size()
        for sec, cnt in counts.items():
            self.counter.add(int(sec), int(cnt))

        current_sec = int(df_fatal["event_sec"].max())
        self.counter.expire(current_sec)

        if self.counter.total > self.threshold:
            if self.last_alert_ts is None or (current_sec - self.last_alert_ts) >= self.cooldown_sec:
                self.last_alert_ts = current_sec
                return [
                    Alert(
                        rule_name=self.name,
                        message=f"Global fatal errors in last 1 minute: {self.counter.total} (> {self.threshold})",
                        event_ts=current_sec,
                        context={"window_sec": 60, "count": self.counter.total},
                    )
                ]

        return []
