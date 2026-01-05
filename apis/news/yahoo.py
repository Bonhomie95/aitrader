import requests
from typing import List, Dict, Any
from datetime import datetime, timedelta

YAHOO_NEWS_ENDPOINT = "https://query1.finance.yahoo.com/v1/finance/search"


def fetch_yahoo_news(symbol: str, lookback_hours: int = 48) -> List[Dict[str, Any]]:
    params = {
        "q": symbol,
        "quotesCount": 0,
        "newsCount": 20,
    }
    r = requests.get(YAHOO_NEWS_ENDPOINT, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()

    cutoff = datetime.utcnow() - timedelta(hours=lookback_hours)
    items: List[Dict[str, Any]] = []

    for n in data.get("news", []):
        ts = n.get("providerPublishTime")
        if not isinstance(ts, int):
            continue
        published = datetime.utcfromtimestamp(ts)
        if published < cutoff:
            continue

        items.append(
            {
                "title": n.get("title", ""),
                "summary": n.get("summary", ""),
                "publisher": n.get("publisher", ""),
                "published_at": published.isoformat(),
                "link": n.get("link", ""),
            }
        )

    return items
