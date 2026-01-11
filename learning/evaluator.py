# learning/evaluator.py
from datetime import datetime
from storage.predictions import fetch_due_predictions, mark_evaluated
from storage.performance import init_performance_table
from learning.updater import process_prediction
from apis.schwab.market_data import SchwabMarketData
from apis.schwab.quotes import SchwabQuotes
from utils.logger import setup_logger
from paper.engine import PaperTradingEngine
from paper.reporter import report

log = setup_logger("evaluator")


def evaluate_due_predictions(limit: int = 50) -> None:
    """
    Pull due predictions, fetch exit price (Phase 8),
    update learning memory, and run paper trading simulation.
    """
    init_performance_table()

    due = fetch_due_predictions(limit=limit)
    if not due:
        log.info("⏳ No due predictions to evaluate.")
        return

    market = SchwabMarketData()
    quotes = SchwabQuotes()
    paper = PaperTradingEngine()

    evaluated_count = 0

    for p in due:
        pid = int(p["id"])
        symbol = str(p["symbol"])
        action = str(p["action"]).upper()
        confidence = float(p["confidence"])
        entry_price = float(p["entry_price"])
        regime = str(p["regime"])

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
            # Phase 8: intraday quote exit
            # -----------------------------
            entry_ts = datetime.fromisoformat(p["entry_ts"])
            elapsed_minutes = (datetime.utcnow() - entry_ts).total_seconds() / 60

            if elapsed_minutes < 1440:  # intraday / swing
                try:
                    q = quotes.get_quote(symbol)
                    quote = q.get(symbol) or q.get(symbol.upper())

                    if not isinstance(quote, dict):
                        raise RuntimeError("Malformed quote response")

                    last_price = (
                        quote.get("last") or quote.get("mark") or quote.get("close")
                    )

                    if not isinstance(last_price, (int, float)):
                        raise RuntimeError("Invalid quote price")

                    exit_price = float(last_price)

                except Exception as qe:
                    log.warning(f"{symbol}: quote fallback → daily close ({qe})")
                    exit_price = daily_close
            else:
                # long horizon → daily close
                exit_price = daily_close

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

    # -----------------------------
    # Report
    # -----------------------------
    if evaluated_count > 0:
        report(paper.account)

