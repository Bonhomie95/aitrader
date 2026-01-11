from __future__ import annotations

from storage.policy import set_policy

DEFAULT_ACTION_FLOORS_BY_REGIME = {
    "bull": {"BUY": 0.70, "SELL": 0.74, "HOLD": 0.55},
    "bear": {"BUY": 0.78, "SELL": 0.70, "HOLD": 0.58},
    "sideways": {"BUY": 0.80, "SELL": 0.80, "HOLD": 0.60},
}


def init_action_floors_policy() -> None:
    # Safe to call repeatedly; just sets baseline once if you want.
    set_policy("action_floors_by_regime", DEFAULT_ACTION_FLOORS_BY_REGIME)
