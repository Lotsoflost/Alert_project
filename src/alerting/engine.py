from __future__ import annotations

import logging
from typing import List

import pandas as pd

from alerting.alerts.manager import AlertManager
from alerting.alerts.sinks.console import ConsoleSink
from alerting.alerts.sinks.telegram import TelegramSink
from alerting.config import Settings
from alerting.processing.normalize import normalize_chunk
from alerting.rules.base import Rule
from alerting.rules.bundle_fatal_1h import BundleFatalErrors1HRule
from alerting.rules.global_fatal_1m import GlobalFatalErrors1MRule

logger = logging.getLogger("alerting.engine")


class Engine:
    def __init__(self, rules: List[Rule], alert_manager: AlertManager, settings: Settings) -> None:
        self.rules = rules
        self.alert_manager = alert_manager
        self.settings = settings

    def process_file(self, filepath: str, chunksize: int) -> None:
        logger.info("Processing file: %s", filepath)

        # Important: file may contain quoted newlines.
        # Pandas C-engine supports this generally; we keep defaults and add robustness.
        reader = pd.read_csv(
            filepath,
            header=None,
            on_bad_lines="skip",
            low_memory=False,
            chunksize=chunksize,
        )

        # The dataset in the task statement has known column order, but the sample shows numeric headers 0..23.
        # We'll map to expected columns if needed in normalize step.
        for chunk in reader:
            df = normalize_chunk(chunk)
            if df.empty:
                continue

            # filter "fatal" events (configured as severity == Error)
            df_fatal = df[df["severity"].isin(self.settings.fatal_severities)]
            if df_fatal.empty:
                continue

            alerts = []
            for rule in self.rules:
                alerts.extend(rule.process(df_fatal))

            if alerts:
                self.alert_manager.publish(alerts)


def build_engine(settings: Settings) -> Engine:
    sinks = []
    if settings.enable_console_sink:
        sinks.append(ConsoleSink())
    if settings.enable_telegram_sink:
        sinks.append(TelegramSink(settings.telegram_bot_token, settings.telegram_chat_id))

    alert_manager = AlertManager(sinks=sinks)

    # Rule registry (simple + explicit)
    rules: List[Rule] = [
        GlobalFatalErrors1MRule(
            threshold=settings.global_1m_threshold,
            cooldown_sec=settings.alert_cooldown_sec,
        ),
        BundleFatalErrors1HRule(
            threshold=settings.bundle_1h_threshold,
            cooldown_sec=settings.alert_cooldown_sec,
        ),
    ]

    return Engine(rules=rules, alert_manager=alert_manager, settings=settings)
