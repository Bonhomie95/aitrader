import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD, sma_indicator
from ta.volatility import AverageTrueRange

def compute_technical_indicators(candles: list[dict]) -> dict:
    if not candles:
        return {}

    df = pd.DataFrame(candles)

    for col in ("close", "high", "low", "volume"):
        df[col] = df[col].astype(float)

    rsi = RSIIndicator(close=df["close"], window=14).rsi()
    macd = MACD(df["close"])

    df["rsi"] = rsi
    df["macd"] = macd.macd()
    df["macd_signal"] = macd.macd_signal()
    df["sma_20"] = sma_indicator(df["close"], window=20)
    df["sma_50"] = sma_indicator(df["close"], window=50)
    df["atr"] = AverageTrueRange(
        high=df["high"],
        low=df["low"],
        close=df["close"],
        window=14,
    ).average_true_range()

    latest = df.iloc[-1]

    return {
        "rsi": round(float(latest["rsi"]), 2),
        "macd": round(float(latest["macd"]), 4),
        "macd_signal": round(float(latest["macd_signal"]), 4),
        "sma_20": round(float(latest["sma_20"]), 2),
        "sma_50": round(float(latest["sma_50"]), 2),
        "atr": round(float(latest["atr"]), 4),
        "close": round(float(latest["close"]), 2),
    }
