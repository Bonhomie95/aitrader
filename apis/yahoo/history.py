# apis/yahoo/history.py
import time
import random
import requests
from typing import List, Dict

BASE = "https://query1.finance.yahoo.com/v8/finance/chart"

# Reusable session (VERY IMPORTANT)
_session = requests.Session()
_session.headers.update(
    {
        # Realistic browser UA
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json",
        "Accept-Language": "en-US,en;q=0.9",
    }
)


def fetch_price_history(
    symbol: str,
    range_: str = "6mo",
    interval: str = "1d",
    max_retries: int = 3,
) -> List[Dict]:
    """
    Polite Yahoo Finance history fetcher with retry & backoff.
    """
    url = f"{BASE}/{symbol}"
    params = {
        "range": range_,
        "interval": interval,
        "includePrePost": False,
    }

    for attempt in range(1, max_retries + 1):
        r = _session.get(url, params=params, timeout=10)

        if r.status_code == 429:
            # exponential backoff + jitter
            sleep_time = (2**attempt) + random.uniform(0.5, 1.5)
            time.sleep(sleep_time)
            continue

        r.raise_for_status()

        data = r.json()
        result = data["chart"]["result"]

        if not result:
            raise RuntimeError("Yahoo returned empty result")

        result = result[0]
        quote = result["indicators"]["quote"][0]
        timestamps = result["timestamp"]

        candles = []
        for i, ts in enumerate(timestamps):
            close = quote["close"][i]
            if close is None:
                continue

            candles.append(
                {
                    "open": quote["open"][i],
                    "high": quote["high"][i],
                    "low": quote["low"][i],
                    "close": close,
                    "volume": quote["volume"][i],
                    "timestamp": ts,
                }
            )

        return candles

    raise RuntimeError(f"Yahoo rate-limited after {max_retries} retries")
