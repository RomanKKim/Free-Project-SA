from typing import Dict, Tuple

import pandas as pd

from stock_analysis.analysis import backtest_moving_average_strategy, calculate_pe_ratio, calculate_volatility


def generate_insights(ticker: str, df: pd.DataFrame) -> Dict[str, str]:
    """
    Create human-readable insights from processed indicator data.
    """
    pe = calculate_pe_ratio(ticker)
    vol = calculate_volatility(df)

    trend = "upward" if df["Close"].iloc[-10:].mean() > df["50_MA"].iloc[-10:].mean() else "sideways/downward"

    insights = {
        "trend": f"{ticker.upper()} shows an {trend} trend over the last 10 sessions.",
        "pe_ratio": f"P/E: {pe}" if pe else "P/E: unavailable from Yahoo Finance",
        "volatility": f"Annualized volatility (30d): {vol:.2%}" if vol == vol else "Volatility unavailable",
    }

    backtest = backtest_moving_average_strategy(df)
    insights["backtest"] = (
        f"MA crossover backtest total return {backtest['total_return_pct']}%, "
        f"max drawdown {backtest['max_drawdown_pct']}%, "
        f"{backtest['positions_taken']} entries."
    )
    return insights


def give_suggestion(
    df: pd.DataFrame, rsi_buy: float = 30.0, rsi_sell: float = 70.0
) -> Tuple[str, Dict[str, str]]:
    """
    Determine Buy/Hold/Sell recommendation using MA crossovers and RSI thresholds.
    """
    last = df.iloc[-1]

    if last["50_MA"] > last["200_MA"]:
        ma_signal = "Buy"
    elif last["50_MA"] < last["200_MA"]:
        ma_signal = "Sell"
    else:
        ma_signal = "Hold"

    if last["RSI"] < rsi_buy:
        rsi_signal = "Buy"
    elif last["RSI"] > rsi_sell:
        rsi_signal = "Sell"
    else:
        rsi_signal = "Hold"

    if ma_signal == "Buy" and rsi_signal == "Buy":
        suggestion = "Buy"
    elif ma_signal == "Sell" and rsi_signal == "Sell":
        suggestion = "Sell"
    else:
        suggestion = "Hold"

    details = {
        "moving_average_signal": ma_signal,
        "rsi_signal": rsi_signal,
        "latest_rsi": f"{last['RSI']:.2f}",
        "50_ma": f"{last['50_MA']:.2f}",
        "200_ma": f"{last['200_MA']:.2f}",
    }
    return suggestion, details
