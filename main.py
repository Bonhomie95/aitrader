from apis.schwab.market_data import SchwabMarketData
from config.symbols import ALL_SYMBOLS
from storage.predictions import init_predictions_table, save_prediction
from utils.logger import setup_logger
from features.assembler import build_feature_set
from ai.decision_engine import DecisionEngine
from config.settings import horizon_minutes
from execution.signals import export_signal


log = setup_logger("ai-trader")


def main() -> None:
    log.info("🚀 AI Trader starting (Phase 6.1 – News-aware + Signals)")

    # -----------------------------
    # Init
    # -----------------------------
    init_predictions_table()
    market = SchwabMarketData()
    engine = DecisionEngine()

    # -----------------------------
    # Main loop
    # -----------------------------
    for symbol in ALL_SYMBOLS:
        try:
            data = market.get_daily_history(symbol)

            if not isinstance(data, dict):
                raise RuntimeError("Invalid Schwab response")

            candles = data.get("candles")
            if not isinstance(candles, list) or not candles:
                raise RuntimeError("No candle data")

            # -----------------------------
            # Feature building
            # -----------------------------
            features = build_feature_set(candles)

            # -----------------------------
            # Decision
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
            if decision["passed_gate"]:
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
