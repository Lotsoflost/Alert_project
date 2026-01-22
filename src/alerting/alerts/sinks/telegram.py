from __future__ import annotations

import requests

from alerting.alerts.models import Alert


class TelegramSink:
    def __init__(self, bot_token: str, chat_id: str) -> None:
        if not bot_token or not chat_id:
            raise ValueError("TelegramSink requires TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
        self.bot_token = bot_token
        self.chat_id = chat_id

    def send(self, alert: Alert) -> None:
        text = f"🚨 {alert.rule_name}\n{alert.message}\n\nContext: {alert.context}"
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        resp = requests.post(
            url,
            json={"chat_id": self.chat_id, "text": text},
            timeout=10,
        )
        resp.raise_for_status()
