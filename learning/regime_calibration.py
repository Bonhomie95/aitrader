from learning.calibration_curves import (
    fetch_calibration_samples,
    compute_reliability_bins,
    fit_isotonic_like_map,
)
from storage.policy import set_policy

REGIMES = ["bull", "bear", "sideways"]

def run_regime_calibration():
    out = {}

    for regime in REGIMES:
        samples = fetch_calibration_samples(
            limit=5000,
            include_hold=False,
            regime=regime,  # filter by regime
        )

        bins = compute_reliability_bins(samples, n_bins=10)
        mapping = fit_isotonic_like_map(bins)

        base_threshold = {
            "bull": 0.68,
            "bear": 0.74,
            "sideways": 0.78,
        }[regime]

        out[regime] = {
            "mapping": mapping,
            "base_threshold": base_threshold,
        }

    set_policy("regime_confidence_calibration", out)
