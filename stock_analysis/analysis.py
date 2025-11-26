from typing import Dict, Optional

import numpy as np
import pandas as pd
import yfinance as yf


def calculate_pe_ratio(ticker: str) -> Optional[float]:
    """
    Attempt to calculate P/E using Yahoo Finance fundamentals.
    """
    try:
        info = yf.Ticker(ticker).info
    except Exception:
        return None
    eps = info.get("trailingEps") or info.get("forwardEps")
    price = info.get("currentPrice") or info.get("regularMarketPrice")
    if eps and price:
        try:
            return round(price / eps, 2)
        except ZeroDivisionError:
            return None
    trailing_pe = info.get("trailingPE")
    if trailing_pe:
        return round(trailing_pe, 2)
    return None


def calculate_volatility(df: pd.DataFrame, window: int = 30) -> float:
    """
    Annualized volatility based on rolling standard deviation of daily returns.
    """
    if "Daily_Return" not in df:
        raise ValueError("Daily_Return column missing; run clean_data first.")
    rolling_std = df["Daily_Return"].rolling(window=window, min_periods=10).std()
    annualized = rolling_std.iloc[-1] * np.sqrt(252)
    return round(float(annualized), 4) if not np.isnan(annualized) else float("nan")


def backtest_moving_average_strategy(
    df: pd.DataFrame, short_window: int = 50, long_window: int = 200
) -> Dict[str, float]:
    """
    Simple moving-average crossover backtest on historical closes.
    """
    prices = df["Close"]
    short_ma = prices.rolling(window=short_window, min_periods=10).mean()
    long_ma = prices.rolling(window=long_window, min_periods=20).mean()

    signals = (short_ma > long_ma).astype(int)
    positions = signals.diff().fillna(0)
    returns = df["Daily_Return"].fillna(0)

    strategy_returns = returns * signals.shift(1).fillna(0)
    cumulative = (1 + strategy_returns).cumprod()
    total_return = cumulative.iloc[-1] - 1
    max_drawdown = ((cumulative.cummax() - cumulative) / cumulative.cummax()).max()

    return {
        "total_return_pct": round(total_return * 100, 2),
        "max_drawdown_pct": round(max_drawdown * 100, 2),
        "positions_taken": int(positions.ne(0).sum()),
    }


def summarize_indicators(df: pd.DataFrame) -> Dict[str, float]:
    """
    Provide a snapshot of latest indicator values.
    """
    last = df.iloc[-1]
    return {
        "close": round(float(last["Close"]), 2),
        "50_ma": round(float(last.get("50_MA", float("nan"))), 2),
        "200_ma": round(float(last.get("200_MA", float("nan"))), 2),
        "rsi": round(float(last.get("RSI", float("nan"))), 2),
        "macd": round(float(last.get("MACD", float("nan"))), 4),
        "bollinger_width": round(
            float((last.get("BB_Upper") - last.get("BB_Lower")) / last["Close"]), 4
        )
        if last.get("BB_Upper") is not None and last.get("BB_Lower") is not None
        else float("nan"),
    }
