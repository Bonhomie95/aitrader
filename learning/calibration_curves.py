from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, List, Tuple, Optional
import csv
import os

from storage.database import get_connection
from config.settings import settings


@dataclass
class BinStats:
    bin_lo: float
    bin_hi: float
    count: int
    avg_conf: float
    win_rate: float


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def fetch_calibration_samples(
    limit: int = 5000,
    include_hold: bool = False,
    regime: str | None = None,
) -> List[Tuple[float, int]]:
    """
    Returns list of (confidence, win) samples from evaluated predictions.
    win = 1 if reward > 0 else 0
    Optionally filters by market regime.
    """
    from storage.performance import init_performance_table
    init_performance_table()

    conn = get_connection()

    where_clauses = ["p.evaluated = 1"]
    params: list[Any] = []

    if not include_hold:
        where_clauses.append("p.action != 'HOLD'")

    if regime:
        where_clauses.append("p.regime = ?")
        params.append(regime)

    where_sql = " AND ".join(where_clauses)

    rows = conn.execute(
        f"""
        SELECT
            p.confidence AS confidence,
            f.reward AS reward
        FROM performance f
        JOIN predictions p ON p.id = f.prediction_id
        WHERE {where_sql}
        ORDER BY f.evaluated_at DESC
        LIMIT ?
        """,
        (*params, limit),
    ).fetchall()

    samples: List[Tuple[float, int]] = []

    for r in rows:
        conf = float(r["confidence"])
        reward = float(r["reward"])
        win = 1 if reward > 0 else 0
        samples.append((_clamp01(conf), win))

    return samples


def compute_reliability_bins(
    samples: List[Tuple[float, int]],
    n_bins: int = 10,
) -> List[BinStats]:
    """
    Standard reliability diagram bins.
    """
    if not samples:
        return []

    bins: List[List[Tuple[float, int]]] = [[] for _ in range(n_bins)]

    for conf, win in samples:
        idx = min(n_bins - 1, int(conf * n_bins))
        bins[idx].append((conf, win))

    stats: List[BinStats] = []
    for i, b in enumerate(bins):
        lo = i / n_bins
        hi = (i + 1) / n_bins
        if not b:
            stats.append(BinStats(lo, hi, 0, 0.0, 0.0))
            continue
        avg_conf = sum(x for x, _ in b) / len(b)
        win_rate = sum(w for _, w in b) / len(b)
        stats.append(BinStats(lo, hi, len(b), round(avg_conf, 4), round(win_rate, 4)))

    return stats


def expected_calibration_error(bin_stats: List[BinStats]) -> float:
    """
    ECE = sum_k (n_k / n) * |acc_k - conf_k|
    """
    total = sum(b.count for b in bin_stats)
    if total == 0:
        return 0.0

    ece = 0.0
    for b in bin_stats:
        if b.count == 0:
            continue
        weight = b.count / total
        ece += weight * abs(b.win_rate - b.avg_conf)

    return round(ece, 4)


def brier_score(samples: List[Tuple[float, int]]) -> float:
    """
    Brier = mean((p - y)^2)
    """
    if not samples:
        return 0.0
    s = 0.0
    for p, y in samples:
        s += (p - y) ** 2
    return round(s / len(samples), 6)


def fit_isotonic_like_map(
    bin_stats: List[BinStats],
) -> List[Tuple[float, float]]:
    """
    Simple monotonic calibration map using bin midpoints and pooled adjacent violators (PAV-like).
    We keep it lightweight: enforce non-decreasing win_rate across bins by pooling.

    Returns list of (x_conf, y_calibrated) points to be used in piecewise linear mapping.
    """
    # Use bin midpoints as x; win_rate as y
    points: List[Tuple[float, float, int]] = []
    for b in bin_stats:
        if b.count == 0:
            continue
        x = (b.bin_lo + b.bin_hi) / 2.0
        y = b.win_rate
        points.append((x, y, b.count))

    if not points:
        return [(0.0, 0.0), (1.0, 1.0)]

    # Pool adjacent violators for monotonic y
    pooled: List[Tuple[float, float, int]] = []
    for x, y, w in points:
        pooled.append((x, y, w))
        while len(pooled) >= 2 and pooled[-2][1] > pooled[-1][1]:
            x1, y1, w1 = pooled[-2]
            x2, y2, w2 = pooled[-1]
            w = w1 + w2
            y = (y1 * w1 + y2 * w2) / w
            x = (x1 * w1 + x2 * w2) / w
            pooled = pooled[:-2]
            pooled.append((x, y, w))

    # Return as (x, y) sorted by x
    out = sorted([(round(x, 4), round(_clamp01(y), 4)) for x, y, _ in pooled], key=lambda t: t[0])

    # Add endpoints for stable interpolation
    if out[0][0] > 0.0:
        out = [(0.0, out[0][1])] + out
    if out[-1][0] < 1.0:
        out = out + [(1.0, out[-1][1])]

    return out


def apply_calibration_map(conf: float, mapping: List[Tuple[float, float]]) -> float:
    """
    Piecewise linear interpolation on mapping points.
    """
    conf = _clamp01(conf)
    if not mapping:
        return conf

    if conf <= mapping[0][0]:
        return float(mapping[0][1])
    if conf >= mapping[-1][0]:
        return float(mapping[-1][1])

    for i in range(1, len(mapping)):
        x0, y0 = mapping[i - 1]
        x1, y1 = mapping[i]
        if x0 <= conf <= x1:
            if x1 == x0:
                return float(y1)
            t = (conf - x0) / (x1 - x0)
            return float(round(y0 + t * (y1 - y0), 4))

    return conf


def export_bins_csv(bin_stats: List[BinStats], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["bin_lo", "bin_hi", "count", "avg_conf", "win_rate"])
        for b in bin_stats:
            w.writerow([b.bin_lo, b.bin_hi, b.count, b.avg_conf, b.win_rate])


def run_calibration_report(
    n_bins: int = 10,
    sample_limit: int = 5000,
    include_hold: bool = False,
) -> Dict[str, Any]:
    samples = fetch_calibration_samples(limit=sample_limit, include_hold=include_hold)
    bins = compute_reliability_bins(samples, n_bins=n_bins)

    ece = expected_calibration_error(bins)
    brier = brier_score(samples)
    mapping = fit_isotonic_like_map(bins)

    # Persist mapping to policy so DecisionEngine can use it
    from storage.policy import set_policy
    set_policy("confidence_calibration", {"mapping": mapping, "n_bins": n_bins})

    # Export CSV for inspection
    out_dir = getattr(settings, "SIGNAL_OUT_DIR", "./signals")
    export_bins_csv(bins, os.path.join(out_dir, "calibration_bins.csv"))

    return {
        "samples": len(samples),
        "bins": [b.__dict__ for b in bins],
        "ece": ece,
        "brier": brier,
        "mapping": mapping,
        "csv": os.path.join(out_dir, "calibration_bins.csv"),
    }
