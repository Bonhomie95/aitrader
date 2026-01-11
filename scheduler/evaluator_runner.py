from utils.logger import setup_logger
from storage.performance import init_performance_table
from learning.evaluator import evaluate_due_predictions

log = setup_logger("scheduler")


def run_evaluator_once() -> None:
    init_performance_table()
    evaluate_due_predictions(limit=50)
    log.info("✅ Evaluator run complete")


if __name__ == "__main__":
    run_evaluator_once()
