from __future__ import annotations

import logging
from typing import List, Protocol

from alerting.alerts.models import Alert

logger = logging.getLogger("alerting.alerts.manager")


class AlertSink(Protocol):
    def send(self, alert: Alert) -> None: ...


class AlertManager:
    def __init__(self, sinks: List[AlertSink]) -> None:
        self.sinks = sinks

    def publish(self, alerts: List[Alert]) -> None:
        for alert in alerts:
            for sink in self.sinks:
                try:
                    sink.send(alert)
                except Exception:
                    logger.exception("Alert sink failed: %s", sink.__class__.__name__)
