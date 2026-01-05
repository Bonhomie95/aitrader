from typing import List
from paper.trade import Trade
from config.settings import settings


class PaperAccount:
    def __init__(self) -> None:
        self.start_balance = settings.PAPER_START_BALANCE
        self.balance = self.start_balance
        self.equity_curve: List[float] = [self.balance]
        self.trades: List[Trade] = []

    def apply_trade(self, trade: Trade) -> None:
        self.balance += trade.pnl
        self.trades.append(trade)
        self.equity_curve.append(self.balance)
