from paper.account import PaperAccount
from paper.trade import Trade
from config.settings import settings


class PaperTradingEngine:
    def __init__(self) -> None:
        self.account = PaperAccount()

    def simulate_trade(
        self,
        symbol: str,
        action: str,
        entry_price: float,
        exit_price: float,
        confidence: float,
    ) -> None:
        # risk-based position sizing
        risk_capital = self.account.balance * settings.PAPER_POSITION_RISK
        size = risk_capital / entry_price if entry_price > 0 else 0.0

        if action == "BUY":
            pnl = (exit_price - entry_price) * size
        elif action == "SELL":
            pnl = (entry_price - exit_price) * size
        else:
            return  # HOLD -> no trade

        trade = Trade(
            symbol=symbol,
            action=action,
            entry_price=entry_price,
            exit_price=exit_price,
            size=size,
            pnl=pnl,
            confidence=confidence,
        )

        self.account.apply_trade(trade)
