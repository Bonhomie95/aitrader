from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple

from storage.database import get_connection


@dataclass
class CalSample:
    confidence: float
    win: int  # 1 or 0
    regime: str
    action: str


def fetch_calibration_samples(
    limit: int = 5000,
    include_hold: bool = False,
    regime: Optional[str] = None,
) -> List[CalSample]:
    """
    Pull evaluated outcomes from performance table.
    If regime is provided, filter by it (bull/bear/sideways).
    """
    conn = get_connection()

    where = []
    params: list[Any] = []

    if not include_hold:
        where.append("action != 'HOLD'")

    if regime:
        where.append("regime = ?")
        params.append(str(regime))

    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    rows = conn.execute(
        f"""
        SELECT confidence, win, regime, action
        FROM performance
        {where_sql}
        ORDER BY id DESC
        LIMIT ?
        """,
        (*params, int(limit)),
    ).fetchall()

    out: List[CalSample] = []
    for r in rows:
        c = float(r["confidence"])
        w = int(r["win"])
        out.append(
            CalSample(
                confidence=c, win=w, regime=str(r["regime"]), action=str(r["action"])
            )
        )
    return out


def compute_reliability_bins(
    samples: List[CalSample],
    n_bins: int = 10,
) -> List[Dict[str, float]]:
    """
    Produce reliability bins: predicted_confidence vs observed_win_rate.
    """
    if not samples:
        return []

    xs = [s.confidence for s in samples]
    min_c = max(0.0, min(xs))
    max_c = min(1.0, max(xs))

    if max_c - min_c < 1e-9:
        # All confidences identical -> single bin
        win_rate = sum(s.win for s in samples) / max(1, len(samples))
        return [
            {
                "bin_center": float(min_c),
                "avg_conf": float(min_c),
                "win_rate": float(win_rate),
                "count": float(len(samples)),
            }
        ]

    # uniform bins across [min_c, max_c]
    edges: List[float] = []
    step = (max_c - min_c) / n_bins
    for i in range(n_bins + 1):
        edges.append(min_c + i * step)

    bins: List[List[CalSample]] = [[] for _ in range(n_bins)]
    for s in samples:
        # map to bin index
        idx = int((s.confidence - min_c) / step) if step > 0 else 0
        if idx >= n_bins:
            idx = n_bins - 1
        if idx < 0:
            idx = 0
        bins[idx].append(s)

    out: List[Dict[str, float]] = []
    for i, bucket in enumerate(bins):
        if not bucket:
            continue
        avg_conf = sum(b.confidence for b in bucket) / len(bucket)
        win_rate = sum(b.win for b in bucket) / len(bucket)
        bin_center = (edges[i] + edges[i + 1]) / 2

        out.append(
            {
                "bin_center": float(bin_center),
                "avg_conf": float(avg_conf),
                "win_rate": float(win_rate),
                "count": float(len(bucket)),
            }
        )

    return out


def fit_isotonic_like_map(
    bins: List[Dict[str, float]],
) -> List[Tuple[float, float]]:
    """
    Approximate isotonic regression:
    Make win_rate monotonic non-decreasing over increasing avg_conf.
    Output mapping points: (confidence_in, calibrated_out)
    """
    if not bins:
        return []

    # sort by avg_conf ascending
    bins_sorted = sorted(bins, key=lambda b: float(b["avg_conf"]))
    xs = [float(b["avg_conf"]) for b in bins_sorted]
    ys = [float(b["win_rate"]) for b in bins_sorted]

    # pool-adjacent-violators (PAV) style merge
    blocks: List[Dict[str, float]] = []
    for x, y, b in zip(xs, ys, bins_sorted):
        blocks.append(
            {
                "x_sum": x * float(b["count"]),
                "w_sum": float(b["count"]),
                "y_sum": y * float(b["count"]),
            }
        )

        # fix violations: ensure non-decreasing y_avg
        while len(blocks) >= 2:
            y1 = blocks[-2]["y_sum"] / max(1e-9, blocks[-2]["w_sum"])
            y2 = blocks[-1]["y_sum"] / max(1e-9, blocks[-1]["w_sum"])
            if y2 + 1e-12 < y1:
                # merge last two
                m = {
                    "x_sum": blocks[-2]["x_sum"] + blocks[-1]["x_sum"],
                    "w_sum": blocks[-2]["w_sum"] + blocks[-1]["w_sum"],
                    "y_sum": blocks[-2]["y_sum"] + blocks[-1]["y_sum"],
                }
                blocks = blocks[:-2] + [m]
            else:
                break

    mapping: List[Tuple[float, float]] = []
    for blk in blocks:
        x_avg = blk["x_sum"] / max(1e-9, blk["w_sum"])
        y_avg = blk["y_sum"] / max(1e-9, blk["w_sum"])
        mapping.append((float(x_avg), float(y_avg)))

    # enforce 0..1 clamp
    mapping = [(max(0.0, min(1.0, x)), max(0.0, min(1.0, y))) for x, y in mapping]
    mapping.sort(key=lambda p: p[0])
    return mapping


def apply_calibration_map(
    confidence: float, mapping: List[Tuple[float, float]]
) -> float:
    """
    Piecewise-linear interpolation across mapping points.
    """
    c = float(confidence)
    if not mapping:
        return max(0.0, min(1.0, c))

    c = max(0.0, min(1.0, c))

    if c <= mapping[0][0]:
        return float(mapping[0][1])
    if c >= mapping[-1][0]:
        return float(mapping[-1][1])

    for i in range(len(mapping) - 1):
        x1, y1 = mapping[i]
        x2, y2 = mapping[i + 1]
        if x1 <= c <= x2:
            if abs(x2 - x1) < 1e-9:
                return float(y2)
            t = (c - x1) / (x2 - x1)
            return float(y1 + t * (y2 - y1))

    return float(mapping[-1][1])


def run_calibration_report(
    n_bins: int = 10,
    sample_limit: int = 5000,
    include_hold: bool = False,
    regime: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Compute bins + isotonic-like map.
    """
    samples = fetch_calibration_samples(
        limit=sample_limit, include_hold=include_hold, regime=regime
    )
    bins = compute_reliability_bins(samples, n_bins=n_bins)
    mapping = fit_isotonic_like_map(bins)

    # simple diagnostic metrics
    count = len(samples)
    avg_conf = sum(s.confidence for s in samples) / max(1, count) if count else 0.0
    win_rate = sum(s.win for s in samples) / max(1, count) if count else 0.0

    return {
        "count": count,
        "avg_conf": round(float(avg_conf), 4),
        "win_rate": round(float(win_rate), 4),
        "n_bins": int(n_bins),
        "bins": bins,
        "mapping": [(round(x, 4), round(y, 4)) for x, y in mapping],
        "regime": regime,
        "include_hold": include_hold,
    }
