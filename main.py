# main.py
from apis.schwab.market_data import SchwabMarketData
from config.symbols import ALL_SYMBOLS
from storage.predictions import init_predictions_table, save_prediction
from utils.logger import setup_logger
from features.assembler import build_feature_set
from ai.decision_engine import DecisionEngine

log = setup_logger("ai-trader")


def main() -> None:
    log.info("🚀 AI Trader starting (Phase 4 – Learning Enabled)")

    # --- init ---
    init_predictions_table()
    market = SchwabMarketData()
    engine = DecisionEngine()

    # --- main loop ---
    for symbol in ALL_SYMBOLS:
        try:
            data = market.get_daily_history(symbol)

            if not isinstance(data, dict):
                raise RuntimeError("Invalid Schwab response")

            candles = data.get("candles")
            if not isinstance(candles, list):
                candles = []

            features = build_feature_set(candles)
            decision = engine.decide(symbol, features)

            prediction_id = save_prediction(
                symbol=symbol,
                action=decision["action"],
                confidence=decision["confidence"],
                features=features,
            )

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
