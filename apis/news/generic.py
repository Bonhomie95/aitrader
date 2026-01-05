import requests
from typing import List, Dict, Any
from datetime import datetime, timedelta
from config.settings import settings


NEWSAPI_ENDPOINT = "https://newsapi.org/v2/everything"


def fetch_generic_news(symbol: str) -> List[Dict[str, Any]]:
    """
    Fetch recent news articles related to a symbol using NewsAPI.
    Returns a normalized list compatible with the news pipeline.
    """
    api_key = settings.NEWS_GENERIC_API_KEY
    if not api_key:
        return []

    lookback_hours = int(getattr(settings, "NEWS_LOOKBACK_HOURS", 48))
    from_time = (datetime.utcnow() - timedelta(hours=lookback_hours)).isoformat(timespec="seconds") + "Z"

    params = {
        "q": symbol,
        "from": from_time,
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": 20,
        "apiKey": api_key,
    }

    try:
        r = requests.get(NEWSAPI_ENDPOINT, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
    except Exception:
        # Fail silently — news must never break trading logic
        return []

    articles = data.get("articles", [])
    if not isinstance(articles, list):
        return []

    out: List[Dict[str, Any]] = []

    for a in articles:
        title = a.get("title")
        if not title:
            continue

        out.append({
            "title": title,
            "summary": a.get("description") or a.get("content") or "",
            "publisher": (a.get("source") or {}).get("name", ""),
            "published_at": a.get("publishedAt"),
            "link": a.get("url", ""),
        })

    return out
