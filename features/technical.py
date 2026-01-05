import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD, sma_indicator
from ta.volatility import AverageTrueRange
from typing import Dict, List


def compute_technical_indicators(candles: List[dict]) -> Dict[str, float]:
    if not candles:
        return {}

    # ---- build dataframe ----
    df = pd.DataFrame(candles)

    for col in ("close", "high", "low", "volume"):
        if col in df.columns:
            df[col] = df[col].astype(float)

    close = df["close"].astype(float)
    high = df["high"].astype(float)
    low = df["low"].astype(float)

    # ---- indicators (convert to Series explicitly) ----
    rsi_series = RSIIndicator(close=close, window=14).rsi()
    macd_ind = MACD(close)

    macd_series = macd_ind.macd()
    macd_signal_series = macd_ind.macd_signal()

    sma_20_series = sma_indicator(close, window=20)
    sma_50_series = sma_indicator(close, window=50)

    atr_series = AverageTrueRange(
        high=high,
        low=low,
        close=close,
        window=14,
    ).average_true_range()

    # ---- latest values ----
    latest_idx = -1

    return {
        "rsi": round(float(rsi_series.iloc[latest_idx]), 2),
        "macd": round(float(macd_series.iloc[latest_idx]), 4),
        "macd_signal": round(float(macd_signal_series.iloc[latest_idx]), 4),
        "sma_20": round(float(sma_20_series.iloc[latest_idx]), 2),
        "sma_50": round(float(sma_50_series.iloc[latest_idx]), 2),
        "atr": round(float(atr_series.iloc[latest_idx]), 4),
        "close": round(float(close.iloc[latest_idx]), 2),
    }
