from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import pandas as pd

from alerting.alerts.models import Alert
from alerting.rules.base import Rule, TimeBucketCounter


class BundleFatalErrors1HRule(Rule):
    name = "bundle_fatal_errors_gt_10_per_1h"

    def __init__(self, threshold: int = 10, cooldown_sec: int = 60) -> None:
        self.threshold = threshold
        self.cooldown_sec = cooldown_sec

        # per bundle counters: 60 minute-buckets = last 60 minutes
        self.counters: Dict[str, TimeBucketCounter] = {}
        # last alert time per bundle (in seconds)
        self.last_alert_ts: Dict[str, int] = {}

    def process(self, df_fatal: pd.DataFrame) -> List[Alert]:
        if df_fatal.empty:
            return []

        # group counts by (bundle_id, minute_bucket)
        grouped = df_fatal.groupby(["bundle_id", "event_minute"]).size()

        # update counters
        for (bundle_id, minute_bucket), cnt in grouped.items():
            b = str(bundle_id)
            mb = int(minute_bucket)
            if b not in self.counters:
                self.counters[b] = TimeBucketCounter(window_size=60)
            self.counters[b].add(mb, int(cnt))

        # expire and check per bundle
        current_sec = int(df_fatal["event_sec"].max())
        current_minute = int(df_fatal["event_minute"].max())

        alerts: List[Alert] = []
        for bundle_id, counter in list(self.counters.items()):
            counter.expire(current_minute)

            if counter.total > self.threshold:
                last = self.last_alert_ts.get(bundle_id)
                if last is None or (current_sec - last) >= self.cooldown_sec:
                    self.last_alert_ts[bundle_id] = current_sec
                    alerts.append(
                        Alert(
                            rule_name=self.name,
                            message=(
                                f"Bundle '{bundle_id}' fatal errors in last 1 hour: "
                                f"{counter.total} (> {self.threshold})"
                            ),
                            event_ts=current_sec,
                            context={"bundle_id": bundle_id, "window_min": 60, "count": counter.total},
                        )
                    )

            # optional cleanup if counter is empty
            if counter.total <= 0 and len(counter.buckets) == 0:
                self.counters.pop(bundle_id, None)
                self.last_alert_ts.pop(bundle_id, None)

        return alerts
