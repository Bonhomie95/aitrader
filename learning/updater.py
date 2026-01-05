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
):
    outcome = evaluate_outcome(action, entry_price, exit_price)
    reward = compute_reward(outcome, confidence)

    conn = get_connection()
    conn.execute(
        """
        INSERT INTO performance
        (prediction_id, symbol, action, confidence, outcome, reward)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (prediction_id, symbol, action, confidence, outcome, reward),
    )
    conn.commit()

    update_action_stats(action, reward)
