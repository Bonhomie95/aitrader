from datetime import datetime
from storage.predictions import fetch_due_predictions, mark_evaluated
from storage.performance import init_performance_table
from learning.updater import process_prediction
from apis.schwab.market_data import SchwabMarketData
from utils.logger import setup_logger
from paper.engine import PaperTradingEngine
from paper.reporter import report
from execution.exits import get_exit_price

log = setup_logger("evaluator")


def evaluate_due_predictions(limit: int = 50) -> None:
    """
    Phase 8 evaluator:
    - fetch due predictions
    - compute accurate exit price
    - update learning + paper account
    """
    init_performance_table()

    due = fetch_due_predictions(limit=limit)
    if not due:
        log.info("⏳ No due predictions to evaluate.")
        return

    market = SchwabMarketData()
    paper = PaperTradingEngine()
    evaluated_count = 0

    for p in due:
        pid = int(p["id"])
        symbol = str(p["symbol"])
        action = str(p["action"]).upper()
        confidence = float(p["confidence"])
        entry_price = float(p["entry_price"])
        regime = str(p["regime"])
        entry_ts = str(p["entry_ts"])

        try:
            # -----------------------------
            # Fetch daily candles (fallback)
            # -----------------------------
            data = market.get_daily_history(symbol, period=5)
            if not isinstance(data, dict):
                raise RuntimeError("Invalid Schwab response")

            candles = data.get("candles")
            if not isinstance(candles, list) or not candles:
                raise RuntimeError("No candles for exit pricing")

            daily_close = float(candles[-1]["close"])

            # -----------------------------
            # Phase 8: single-source exit pricing
            # -----------------------------
            exit_price = get_exit_price(
                symbol=symbol,
                action=action,
                entry_price=entry_price,
                entry_ts=entry_ts,
                fallback_close=daily_close,
                confidence=confidence,
            )

            # -----------------------------
            # Paper trading
            # -----------------------------
            paper.simulate_trade(
                symbol=symbol,
                action=action,
                entry_price=entry_price,
                exit_price=exit_price,
                confidence=confidence,
            )

            # -----------------------------
            # Learning update
            # -----------------------------
            process_prediction(
                prediction_id=pid,
                symbol=symbol,
                action=action,
                confidence=confidence,
                entry_price=entry_price,
                exit_price=exit_price,
                regime=regime,
            )

            # -----------------------------
            # Finalize
            # -----------------------------
            mark_evaluated(pid)
            evaluated_count += 1

            log.info(
                f"📈 Evaluated {symbol} #{pid} | "
                f"{action} | entry={entry_price:.2f} exit={exit_price:.2f}"
            )

        except Exception as e:
            log.error(f"❌ Evaluate failed for {symbol} #{pid}: {e}")

    if evaluated_count > 0:
        report(paper.account)
