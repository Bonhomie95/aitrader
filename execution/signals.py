from typing import Dict, Any, List
from datetime import datetime
from config.settings import settings
from execution.sinks.jsonl import write_jsonl
from execution.sinks.csv import write_csv
from execution.sinks.webhook import post_webhook
import os


def export_signal(signal: Dict[str, Any]) -> None:
    """
    Export a single signal to configured sinks.
    """
    os.makedirs(settings.SIGNAL_OUT_DIR, exist_ok=True)

    record = {
        "ts": datetime.utcnow().isoformat(),
        **signal,
    }

    if settings.SIGNAL_EXPORT_JSONL:
        write_jsonl(settings.SIGNAL_OUT_DIR, record)

    if settings.SIGNAL_EXPORT_CSV:
        write_csv(settings.SIGNAL_OUT_DIR, record)

    if settings.SIGNAL_EXPORT_WEBHOOK and settings.SIGNAL_WEBHOOK_URL:
        post_webhook(settings.SIGNAL_WEBHOOK_URL, record)


def export_batch(signals: List[Dict[str, Any]]) -> None:
    for s in signals:
        export_signal(s)
