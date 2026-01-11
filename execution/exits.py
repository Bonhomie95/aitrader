from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Any

from apis.finnhub.quotes import fetch_realtime_price
from utils.logger import setup_logger

log = setup_logger("exit-pricing")


def estimate_slippage(
    confidence: float,
    elapsed_minutes: float,
) -> float:
    """
    Simple time-weighted slippage model.
    Higher confidence + longer hold → less slippage.
    """
    base = 0.002  # 0.2%
    time_factor = min(elapsed_minutes / 240.0, 1.0)  # caps at 4h
    conf_factor = max(0.5, 1.0 - confidence)

    return base * time_factor * conf_factor


def estimate_vwap_like(
    last_price: float,
    confidence: float,
    elapsed_minutes: float,
) -> float:
    """
    Approximates VWAP-like execution using confidence + time decay.
    """
    slippage = estimate_slippage(confidence, elapsed_minutes)
    return float(last_price) * (1.0 - slippage)


def get_exit_price(
    *,
    symbol: str,
    action: str,
    entry_price: float,
    entry_ts: str,
    fallback_close: float,
    confidence: float,
) -> float:
    """
    Phase 8 exit pricing chain:
    1. Realtime quote
    2. VWAP-like estimate
    3. Daily close fallback
    """

    try:
        entry_dt = datetime.fromisoformat(entry_ts)
        elapsed_minutes = (datetime.now(timezone.utc) - entry_dt).total_seconds() / 60.0
    except Exception:
        elapsed_minutes = 9999.0

    # -----------------------------
    # Realtime quote (primary)
    # -----------------------------
    try:
        last_price = fetch_realtime_price(symbol)
        if not isinstance(last_price, (int, float)):
            raise RuntimeError("Invalid realtime price")

        vwap_est = estimate_vwap_like(
            last_price=last_price,
            confidence=confidence,
            elapsed_minutes=elapsed_minutes,
        )

        log.info(
            f"{symbol} exit via quote | raw={last_price:.2f} " f"vwap≈{vwap_est:.2f}"
        )
        return float(vwap_est)

    except Exception as e:
        log.warning(f"{symbol} quote failed → fallback ({e})")

    # -----------------------------
    # Fallback: daily close
    # -----------------------------
    log.info(f"{symbol} exit via daily close | {fallback_close:.2f}")
    return float(fallback_close)
