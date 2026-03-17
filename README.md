<div align="center">

<img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Pandas-Data_Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white" />
<img src="https://img.shields.io/badge/Algorithmic-Trading-1DB954?style=for-the-badge" />
<img src="https://img.shields.io/badge/Backtesting-Engine-FF6B35?style=for-the-badge" />

# 📈 AI Trader

**Algorithmic trading system with automated signal generation and backtesting.**  
Data-driven. Logic-first. No guesswork.

</div>

---

## 🧠 Overview

AI Trader is a Python-based algorithmic trading system designed for automated signal generation, strategy backtesting, and position management. Built around data pipelines and configurable trading logic, it separates signal analysis from execution — making it easy to test and iterate on strategies before going live.

This is an engineering project first. The focus is on clean architecture, testable logic, and reliable data handling.

---

## ✨ Features

### Signal Generation
- Technical indicator computation (RSI, MACD, EMA, Bollinger Bands)
- Multi-timeframe analysis
- Configurable signal rules with AND/OR logic
- Alert system for signal triggers

### Backtesting Engine
- Historical data replay against any configured strategy
- Performance metrics: win rate, drawdown, Sharpe ratio, P&L
- Trade log with entry/exit reasons
- Visual equity curve output

### Position Management
- Automated entry/exit logic based on signal output
- Stop-loss and take-profit configuration
- Position sizing rules
- Risk-per-trade controls

### Data Pipeline
- Market data ingestion from configurable sources
- OHLCV data normalisation and storage
- Incremental updates for live operation

---

## 🛠 Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| Data Processing | Pandas, NumPy |
| Technical Indicators | TA-Lib / pandas-ta |
| Visualisation | Matplotlib, Plotly |
| Data Storage | SQLite / CSV |
| Market Data | Configurable API adapters |
| Scheduling | APScheduler |

---

## 🏗 Project Structure

```
aitrader/
├── core/
│   ├── signals.py         # Indicator computation + signal logic
│   ├── backtest.py        # Historical strategy backtesting engine
│   ├── executor.py        # Trade execution and position management
│   └── risk.py            # Stop-loss, take-profit, sizing rules
├── data/
│   ├── fetcher.py         # Market data ingestion
│   ├── normaliser.py      # OHLCV data cleaning + formatting
│   └── store.py           # Local data storage layer
├── strategies/
│   └── example_strategy.py   # Sample configurable strategy
├── reports/               # Backtest output and trade logs
├── config.yaml            # Strategy and risk parameters
└── main.py                # Entry point
```

---

## 🚀 Getting Started

```bash
git clone https://github.com/Bonhomie95/aitrader.git
cd aitrader

pip install -r requirements.txt
```

**Run a backtest:**
```bash
python main.py --mode backtest --strategy strategies/example_strategy.py --from 2023-01-01 --to 2024-01-01
```

**Run live signal monitoring:**
```bash
python main.py --mode live --strategy strategies/example_strategy.py
```

---

## 📊 Sample Backtest Output

```
Strategy:     EMA Crossover + RSI Filter
Period:       Jan 2023 – Jan 2024
Total Trades: 147
Win Rate:     61.2%
Max Drawdown: 8.4%
Net P&L:      +22.7%
Sharpe Ratio: 1.34
```

---

## ⚠️ Disclaimer

This project is for **educational and research purposes only**. It is not financial advice. Algorithmic trading involves significant financial risk. Always test thoroughly before using real capital.

---

<div align="center">
  <sub>Built by <a href="https://github.com/Bonhomie95">Adeyemi Joseph</a></sub>
</div>
