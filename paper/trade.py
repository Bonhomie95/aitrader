from dataclasses import dataclass


@dataclass
class Trade:
    symbol: str
    action: str  # BUY | SELL
    entry_price: float
    exit_price: float
    size: float  # shares
    pnl: float
    confidence: float
