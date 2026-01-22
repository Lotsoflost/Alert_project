from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List


def _env(name: str, default: str) -> str:
    v = os.getenv(name)
    return v if v is not None and v != "" else default


def _env_int(name: str, default: int) -> int:
    return int(_env(name, str(default)))


def _env_float(name: str, default: float) -> float:
    return float(_env(name, str(default)))


def _env_bool(name: str, default: bool) -> bool:
    v = _env(name, "true" if default else "false").strip().lower()
    return v in ("1", "true", "yes", "y", "on")


@dataclass(frozen=True)
class Settings:
    incoming_dir: str
    processed_dir: str
    failed_dir: str

    poll_interval_sec: float
    chunksize: int

    fatal_severities: List[str]

    global_1m_threshold: int
    bundle_1h_threshold: int
    alert_cooldown_sec: int

    enable_console_sink: bool
    enable_telegram_sink: bool

    telegram_bot_token: str
    telegram_chat_id: str

    @staticmethod
    def from_env() -> "Settings":
        fatal_sev = [s.strip() for s in _env("FATAL_SEVERITIES", "Error").split(",") if s.strip()]

        return Settings(
            incoming_dir=_env("INCOMING_DIR", "/data/incoming"),
            processed_dir=_env("PROCESSED_DIR", "/data/processed"),
            failed_dir=_env("FAILED_DIR", "/data/failed"),
            poll_interval_sec=_env_float("POLL_INTERVAL_SEC", 1.0),
            chunksize=_env_int("CHUNKSIZE", 200_000),
            fatal_severities=fatal_sev,
            global_1m_threshold=_env_int("GLOBAL_1M_THRESHOLD", 10),
            bundle_1h_threshold=_env_int("BUNDLE_1H_THRESHOLD", 10),
            alert_cooldown_sec=_env_int("ALERT_COOLDOWN_SEC", 60),
            enable_console_sink=_env_bool("ENABLE_CONSOLE_SINK", True),
            enable_telegram_sink=_env_bool("ENABLE_TELEGRAM_SINK", False),
            telegram_bot_token=_env("TELEGRAM_BOT_TOKEN", ""),
            telegram_chat_id=_env("TELEGRAM_CHAT_ID", ""),
        )
