from config.symbols import ALL_SYMBOLS
from storage.predictions import init_predictions_table, save_prediction
from utils.logger import setup_logger
from features.assembler import build_feature_set
from ai.decision_engine import DecisionEngine
from config.settings import horizon_minutes
from execution.signals import export_signal

# Data sources (ACTIVE)
from apis.yahoo.history import fetch_price_history

# NOTE:
# - Schwab is NOT used here
# - Finnhub quotes are NOT used here (Phase 8 evaluator only)


log = setup_logger("ai-trader")


def main() -> None:
    log.info("🚀 AI Trader starting (Phase 6.1 – Yahoo + Finnhub wired)")

    # -----------------------------
    # Init
    # -----------------------------
    init_predictions_table()
    engine = DecisionEngine()

    # -----------------------------
    # Main loop
    # -----------------------------
    for symbol in ALL_SYMBOLS:
        try:
            # -----------------------------
            # Fetch historical candles (Yahoo)
            # -----------------------------
            candles = fetch_price_history(
                symbol=symbol,
                range_="6mo",
                interval="1d",
            )

            if not isinstance(candles, list) or not candles:
                raise RuntimeError("No candle data returned")

            # -----------------------------
            # Feature building
            # -----------------------------
            features = build_feature_set(candles)

            # -----------------------------
            # Decision (AI)
            # -----------------------------
            decision = engine.decide(symbol, features)

            # -----------------------------
            # Prediction persistence
            # -----------------------------
            entry_price = float(features["technical"]["close"])
            regime = str(decision.get("regime", features.get("trend", "unknown")))
            threshold = float(decision.get("threshold", 0.70))

            news = decision.get("news", {})
            news_sentiment = float(news.get("sentiment", 0.0))
            news_risk = float(news.get("risk", 0.0))
            news_adjust = float(news.get("confidence_adjust", 0.0))

            prediction_id = save_prediction(
                symbol=symbol,
                action=decision["action"],
                confidence=float(decision["confidence"]),
                threshold=threshold,
                regime=regime,
                entry_price=entry_price,
                horizon_minutes=horizon_minutes(),
                features=features,
                news_sentiment=news_sentiment,
                news_risk=news_risk,
                news_adjust=news_adjust,
            )

            # -----------------------------
            # Signal export (Phase 7)
            # -----------------------------
            if decision.get("passed_gate"):
                export_signal(decision)

            log.info(
                f"✅ {symbol} | "
                f"{decision['action']} "
                f"({decision['confidence']:.2f}) | "
                f"passed_gate={decision['passed_gate']} | "
                f"id={prediction_id}"
            )

        except Exception as e:
            log.error(f"❌ {symbol}: {e}")


if __name__ == "__main__":
    main()
