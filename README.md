# Stock Analysis Project

Python project that fetches equities data from Yahoo Finance, stores it in SQLite, enriches it with common technical indicators, and surfaces insights through an interactive Streamlit dashboard.

## Features
- **Data collection**: `yfinance` download to `data/stocks.db` with caching per ticker.
- **Processing**: forward/back-fill gaps, compute 50/200 MAs, RSI(14), MACD(12/26/9), Bollinger Bands, daily returns.
- **Analysis**: P/E lookup from Yahoo fundamentals, volatility snapshot, MA crossover backtest, indicator summary.
- **Suggestions**: Buy/Hold/Sell based on MA crossovers and configurable RSI thresholds.
- **Visualization**: Price + trend chart, RSI & MACD chart, tabular preview with CSV export.

## Quickstart
1) Create a virtual environment and install dependencies:
```bash
python -m venv .venv
.venv\\Scripts\\activate  # on Windows
pip install -r requirements.txt
```
2) Launch the dashboard:
```bash
streamlit run stock_analysis/dashboard.py
```
3) Enter a ticker (e.g., `AAPL`), pick date range, adjust RSI thresholds, and click **Run Analysis**.

## Modules
- `stock_analysis/data.py`: fetch + cache historical OHLCV in SQLite.
- `stock_analysis/processing.py`: clean data and add indicators.
- `stock_analysis/analysis.py`: P/E lookup, volatility, MA crossover backtest, indicator summary.
- `stock_analysis/insights.py`: human-readable insights and Buy/Hold/Sell logic.
- `stock_analysis/visualization.py`: matplotlib plots used in the dashboard.
- `stock_analysis/dashboard.py`: Streamlit UI tying everything together.

## Notes
- Database lives at `data/stocks.db`. Delete it to force a clean refresh.
- Yahoo fundamentals (for P/E) are not always available; the app handles missing values gracefully.
