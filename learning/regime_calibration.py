from __future__ import annotations

from typing import Dict, Any

from learning.calibration_curves import (
    run_calibration_report,
)
from storage.policy import set_policy
from utils.logger import setup_logger

log = setup_logger("regime-calibration")

REGIMES = ["bull", "bear", "sideways"]

BASE_THRESHOLDS = {
    "bull": 0.68,
    "bear": 0.74,
    "sideways": 0.78,
}


def run_regime_calibration(
    n_bins: int = 10,
    sample_limit: int = 5000,
    include_hold: bool = False,
) -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    for regime in REGIMES:
        report = run_calibration_report(
            n_bins=n_bins,
            sample_limit=sample_limit,
            include_hold=include_hold,
            regime=regime,
        )

        out[regime] = {
            "mapping": report["mapping"],
            "base_threshold": BASE_THRESHOLDS[regime],
            "count": report["count"],
            "avg_conf": report["avg_conf"],
            "win_rate": report["win_rate"],
        }

        log.info(
            f"✅ Regime={regime} | samples={report['count']} "
            f"| avg_conf={report['avg_conf']} | win_rate={report['win_rate']}"
        )

    set_policy("regime_confidence_calibration", out)
    return out
