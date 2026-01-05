import requests
from typing import Dict, Any


def post_webhook(url: str, record: Dict[str, Any]) -> None:
    try:
        r = requests.post(url, json=record, timeout=5)
        r.raise_for_status()
    except Exception:
        # never break signal flow
        pass
