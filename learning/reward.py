def compute_reward(outcome: float, confidence: float) -> float:
    """
    Reward scales with confidence.
    High-confidence wrong predictions are penalized more.
    """
    if outcome > 0:
        return outcome * confidence
    return outcome * (1 + confidence)
