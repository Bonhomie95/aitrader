import requests
from datetime import datetime, timedelta
from config.settings import settings


def fetch_company_news(symbol: str, days: int = 3) -> list[dict]:
    to_date = datetime.utcnow().date()
    from_date = to_date - timedelta(days=days)

    url = "https://finnhub.io/api/v1/company-news"
    params = {
        "symbol": symbol,
        "from": from_date.isoformat(),
        "to": to_date.isoformat(),
        "token": settings.FINNHUB_API_KEY,
    }

    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    return r.json()
