from __future__ import annotations

import json
from datetime import datetime, timezone

from alerting.alerts.models import Alert


class ConsoleSink:
    def send(self, alert: Alert) -> None:
        payload = {
            "rule": alert.rule_name,
            "message": alert.message,
            "event_ts": alert.event_ts,
            "event_time_utc": datetime.fromtimestamp(alert.event_ts, tz=timezone.utc).isoformat(),
            "context": alert.context,
        }
        print(json.dumps(payload, ensure_ascii=False))
