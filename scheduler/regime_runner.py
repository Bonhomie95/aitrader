from utils.logger import setup_logger
from storage.performance import init_performance_table
from learning.regime_calibration import run_regime_calibration

log = setup_logger("scheduler")


def run_regime_calibration_once() -> dict:
    init_performance_table()
    out = run_regime_calibration(n_bins=10, sample_limit=5000, include_hold=False)
    log.info("✅ Stored regime_confidence_calibration policy")
    return out
