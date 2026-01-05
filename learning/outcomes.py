def evaluate_outcome(
    action: str,
    entry_price: float,
    exit_price: float,
    hold_threshold: float = 0.003,
) -> float:
    """
    Returns outcome score:
    +1.0 correct
    0.0 neutral
    -1.0 wrong
    """
    change = (exit_price - entry_price) / entry_price

    if action == "BUY":
        return 1.0 if change > 0 else -1.0
    if action == "SELL":
        return 1.0 if change < 0 else -1.0
    if action == "HOLD":
        return 1.0 if abs(change) < hold_threshold else -0.5

    return 0.0
