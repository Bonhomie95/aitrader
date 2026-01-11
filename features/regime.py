import numpy as np
import pandas as pd
from typing import Literal

Regime = Literal["bull", "bear", "sideways"]


def detect_market_regime(candles: list[dict]) -> Regime:
    if len(candles) < 60:
        return "sideways"

    df = pd.DataFrame(candles)

    for c in ("close", "high", "low"):
        df[c] = df[c].astype(float)

    # ---------- SMA slope ----------
    df["sma_20"] = df["close"].rolling(20).mean()
    df["sma_50"] = df["close"].rolling(50).mean()

    sma_slope = df["sma_20"].iloc[-1] - df["sma_50"].iloc[-1]

    # ---------- MACD histogram ----------
    ema12 = df["close"].ewm(span=12).mean()
    ema26 = df["close"].ewm(span=26).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9).mean()
    hist = macd - signal

    hist_latest = hist.iloc[-1]
    hist_mean = hist.tail(5).mean()

    # ---------- ATR ----------
    tr = pd.concat([
        df["high"] - df["low"],
        (df["high"] - df["close"].shift()).abs(),
        (df["low"] - df["close"].shift()).abs(),
    ], axis=1).max(axis=1)

    atr = tr.rolling(14).mean()
    atr_pct = atr.rank(pct=True).iloc[-1] * 100

    # ---------- Decision rules ----------
    if sma_slope > 0 and hist_latest > 0 and hist_mean > 0 and atr_pct < 70:
        return "bull"

    if sma_slope < 0 and hist_latest < 0 and hist_mean < 0 and atr_pct > 40:
        return "bear"

    if abs(sma_slope) < df["close"].iloc[-1] * 0.002 and abs(hist_latest) < 0.1:
        return "sideways"

    return "sideways"
