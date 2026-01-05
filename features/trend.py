def detect_trend(features: dict) -> str:
    """
    Simple trend logic
    """
    if not features:
        return "unknown"

    close = features["close"]
    sma_20 = features["sma_20"]
    sma_50 = features["sma_50"]

    if close > sma_20 > sma_50:
        return "bull"
    elif close < sma_20 < sma_50:
        return "bear"
    return "sideways"
