from paper.account import PaperAccount
from paper.metrics import max_drawdown, win_rate


def report(account: PaperAccount) -> None:
    pnls = [t.pnl for t in account.trades]

    print("\n📊 PAPER TRADING REPORT")
    print("----------------------")
    print(f"Start balance: {account.start_balance:,.2f}")
    print(f"End balance:   {account.balance:,.2f}")
    print(f"Net PnL:       {account.balance - account.start_balance:,.2f}")
    print(f"Trades:        {len(account.trades)}")
    print(f"Win rate:      {win_rate(pnls) * 100:.2f}%")
    print(f"Max drawdown:  {max_drawdown(account.equity_curve) * 100:.2f}%")
