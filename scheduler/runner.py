from utils.logger import setup_logger
from learning.reflection import run_reflection
from learning.evaluator import evaluate_due_predictions
from learning.news_reflection import run_news_reflection


def run_news_reflection_job():
    policy = run_news_reflection()
    print("🧠 News reflection updated:", policy)


def run_evaluator_once():
    evaluate_due_predictions(limit=50)


def run_calibration_once() -> None:
    from learning.calibration_curves import run_calibration_report

    out = run_calibration_report(n_bins=10, sample_limit=5000, include_hold=False)
    print("📏 Calibration report:")
    print("Samples:", out["samples"])
    print("ECE:", out["ece"])
    print("Brier:", out["brier"])
    print("Bins CSV:", out["csv"])
    print("Map points:", out["mapping"][:6], "...")


log = setup_logger("scheduler")


def run_daily_reflection():
    try:
        policy = run_reflection()
        log.info(f"🧠 Reflection policy updated: {policy}")
    except Exception as e:
        log.error(f"Reflection failed: {e}")
