from utils.logger import setup_logger
from storage.policy import set_policy
from storage.performance import init_performance_table
from learning.calibration_curves import run_calibration_report

log = setup_logger("scheduler")

REGIMES = ["bull", "bear", "sideways"]

BASE_THRESHOLDS = {
    "bull": 0.68,
    "bear": 0.74,
    "sideways": 0.78,
}


def run_calibration_once() -> dict:
    """
    Phase 7.2 + 7.3
    - Global confidence calibration
    - Regime-specific confidence calibration
    - Stores results into policy table
    """
    init_performance_table()

    # --------------------------------------------------
    # Phase 7.2: GLOBAL calibration (baseline)
    # --------------------------------------------------
    global_out = run_calibration_report(
        n_bins=10,
        sample_limit=5000,
        include_hold=False,
        regime=None,  # GLOBAL
    )

    set_policy(
        "confidence_calibration",
        {
            "mapping": global_out["mapping"],
            "n_bins": global_out["n_bins"],
            "count": global_out["count"],
            "avg_conf": global_out["avg_conf"],
            "win_rate": global_out["win_rate"],
        },
    )

    log.info(
        f"✅ Global calibration | samples={global_out['count']} "
        f"| avg_conf={global_out['avg_conf']} | win_rate={global_out['win_rate']}"
    )

    # --------------------------------------------------
    # Phase 7.3: REGIME-SPECIFIC calibration
    # --------------------------------------------------
    regime_maps: dict = {}

    for regime in REGIMES:
        out = run_calibration_report(
            n_bins=8,
            sample_limit=3000,
            include_hold=False,
            regime=regime,
        )

        # Guardrail: skip weak regimes
        if out["count"] < 50:
            log.warning(f"Skipping regime={regime} (samples={out['count']})")
            continue

        regime_maps[regime] = {
            "mapping": out["mapping"],
            "base_threshold": BASE_THRESHOLDS.get(regime, 0.72),
            "count": out["count"],
            "avg_conf": out["avg_conf"],
            "win_rate": out["win_rate"],
        }

        log.info(
            f"📊 Regime calibration | {regime} "
            f"| samples={out['count']} "
            f"| win_rate={out['win_rate']}"
        )

    set_policy("regime_confidence_calibration", regime_maps)

    # --------------------------------------------------
    # Phase 7.4 (scaffold): Action floors per regime
    # --------------------------------------------------
    # NOTE: learning of these comes later; this just
    # ensures policy exists and engine won't break.
    action_floors = {
        "bull": {"BUY": 0.66, "SELL": 0.80, "HOLD": 0.70},
        "bear": {"BUY": 0.80, "SELL": 0.68, "HOLD": 0.72},
        "sideways": {"BUY": 0.75, "SELL": 0.75, "HOLD": 0.70},
    }

    set_policy("action_floors_by_regime", action_floors)

    log.info("Action floors scaffolded (learning comes later)")

    return {
        "global": global_out,
        "regimes": regime_maps,
        "action_floors": action_floors,
    }
