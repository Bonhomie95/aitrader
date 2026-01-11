import requests
from config.settings import settings


def fetch_realtime_price(symbol: str) -> float:
    """
    Returns latest market price.
    """
    url = "https://finnhub.io/api/v1/quote"
    params = {
        "symbol": symbol,
        "token": settings.FINNHUB_API_KEY,
    }

    r = requests.get(url, params=params, timeout=7)
    r.raise_for_status()
    data = r.json()

    price = data.get("c")
    if not isinstance(price, (int, float)):
        raise RuntimeError("Invalid Finnhub quote")

    return float(price)
