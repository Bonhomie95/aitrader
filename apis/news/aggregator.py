from typing import Dict, Any
from config.settings import settings
from apis.news.yahoo import fetch_yahoo_news
from apis.news.generic import fetch_generic_news
from apis.news.normalizer import normalize_news
from apis.news.sentiment import analyze_news


def get_news_impact(symbol: str) -> Dict[str, Any]:
    lookback = int(getattr(settings, "NEWS_LOOKBACK_HOURS", 48))

    yahoo = fetch_yahoo_news(symbol, lookback_hours=lookback)
    generic = fetch_generic_news(symbol)

    items = normalize_news(yahoo + generic)
    impact = analyze_news(items)

    return {
        "items": items,
        "impact": impact,
    }
