from __future__ import annotations

import pandas as pd

from alerting.rules.bundle_fatal_1h import BundleFatalErrors1HRule
from alerting.rules.global_fatal_1m import GlobalFatalErrors1MRule


def _df(events):
    # events: list of tuples (severity, bundle_id, event_sec)
    rows = []
    for sev, bid, sec in events:
        rows.append(
            {
                "severity": sev,
                "bundle_id": bid,
                "date": float(sec),
                "event_sec": sec,
                "event_minute": sec // 60,
            }
        )
    return pd.DataFrame(rows)


def test_global_rule_triggers_over_10_in_1_min():
    rule = GlobalFatalErrors1MRule(threshold=10, cooldown_sec=0)

    base = 1_000_000
    events = [("Error", "x", base + i) for i in range(11)]  # 11 errors in 11 seconds
    alerts = rule.process(_df(events))
    assert len(alerts) == 1
    assert "Global fatal errors" in alerts[0].message


def test_bundle_rule_triggers_over_10_in_1_hour_for_bundle():
    rule = BundleFatalErrors1HRule(threshold=10, cooldown_sec=0)

    base = 2_000_000
    # 11 errors for bundle A within the same hour (even spread by minutes)
    events = [("Error", "bundleA", base + 60 * i) for i in range(11)]
    alerts = rule.process(_df(events))
    assert len(alerts) == 1
    assert "bundleA" in alerts[0].message
