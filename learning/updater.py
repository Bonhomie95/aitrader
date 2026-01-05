from storage.database import get_connection
from learning.outcomes import evaluate_outcome
from learning.reward import compute_reward
from learning.memory import update_action_stats


def process_prediction(
    prediction_id: int,
    symbol: str,
    action: str,
    confidence: float,
    entry_price: float,
    exit_price: float,
    regime: str,
):
    outcome = evaluate_outcome(action, entry_price, exit_price)
    reward = compute_reward(outcome, confidence)

    conn = get_connection()
    conn.execute(
        """
        INSERT INTO performance
        (prediction_id, symbol, action, confidence, regime, entry_price, exit_price, outcome, reward)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            int(prediction_id),
            symbol,
            action,
            float(confidence),
            regime,
            float(entry_price),
            float(exit_price),
            float(outcome),
            float(reward),
        ),
    )
    conn.commit()

    update_action_stats(action, reward)
