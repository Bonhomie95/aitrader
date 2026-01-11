from apis.finnhub.news import fetch_company_news


def get_news_impact(symbol: str) -> dict:
    news = fetch_company_news(symbol)

    if not news:
        return {"impact": {"sentiment": 0.0, "risk": 0.0, "confidence_adjust": 0.0}}

    # Simple heuristic (can evolve)
    sentiment = 0.0
    risk = 0.0

    for item in news[:5]:
        headline = item.get("headline", "").lower()
        if any(w in headline for w in ["lawsuit", "fraud", "sec", "bankrupt"]):
            risk += 0.2
        if any(w in headline for w in ["beats", "growth", "profit", "upgrade"]):
            sentiment += 0.1

    confidence_adjust = sentiment - risk

    return {
        "impact": {
            "sentiment": round(sentiment, 3),
            "risk": round(risk, 3),
            "confidence_adjust": round(confidence_adjust, 3),
            "signals": news[:3],
        }
    }
