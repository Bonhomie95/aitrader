from features.technical import compute_technical_indicators
from features.trend import detect_trend

def build_feature_set(candles: list[dict]) -> dict:
    technical = compute_technical_indicators(candles)
    trend = detect_trend(technical)

    return {
        "technical": technical,
        "trend": trend,
    }
