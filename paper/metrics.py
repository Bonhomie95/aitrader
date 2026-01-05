from typing import List


def max_drawdown(equity: List[float]) -> float:
    peak = equity[0]
    max_dd = 0.0
    for x in equity:
        if x > peak:
            peak = x
        dd = (peak - x) / peak
        max_dd = max(max_dd, dd)
    return round(max_dd, 4)


def win_rate(pnls: List[float]) -> float:
    if not pnls:
        return 0.0
    wins = sum(1 for p in pnls if p > 0)
    return round(wins / len(pnls), 4)
