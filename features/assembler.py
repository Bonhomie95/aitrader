from features.technical import compute_technical_indicators
from features.trend import detect_trend
from features.regime import detect_market_regime


def build_feature_set(candles: list[dict]) -> dict:
    technical = compute_technical_indicators(candles)
    trend = detect_trend(technical)
    regime = detect_market_regime(candles)

    return {
        "technical": technical,
        "trend": trend,
        "regime": regime,
    }
