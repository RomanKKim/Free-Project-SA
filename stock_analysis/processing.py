import pandas as pd

from stock_analysis.data import load_stock_data
from stock_analysis.database import get_connection
from stock_analysis.utils import normalize_ticker


def _calculate_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, pd.NA)
    rsi = 100 - (100 / (1 + rs))
    return rsi.bfill()


def _calculate_macd(close: pd.Series) -> pd.DataFrame:
    ema_fast = close.ewm(span=12, adjust=False).mean()
    ema_slow = close.ewm(span=26, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    histogram = macd_line - signal_line
    return pd.DataFrame(
        {
            "MACD": macd_line,
            "MACD_Signal": signal_line,
            "MACD_Hist": histogram,
        }
    )


def _calculate_bollinger(close: pd.Series, window: int = 20, width: float = 2.0) -> pd.DataFrame:
    sma = close.rolling(window=window, min_periods=window).mean()
    std = close.rolling(window=window, min_periods=window).std()
    return pd.DataFrame(
        {
            "BB_Middle": sma,
            "BB_Upper": sma + width * std,
            "BB_Lower": sma - width * std,
        }
    )


def clean_data(ticker: str, *, overwrite: bool = True) -> pd.DataFrame:
    """
    Clean stored data, compute indicators (MA, RSI, MACD, Bollinger), and persist.
    """
    df = load_stock_data(ticker)
    if df is None or df.empty:
        raise FileNotFoundError(f"No stored data found for {ticker}. Fetch data first.")

    df = df.copy()
    df.sort_values("Date", inplace=True)
    df.ffill(inplace=True)
    df.bfill(inplace=True)

    df["50_MA"] = df["Close"].rolling(window=50, min_periods=10).mean()
    df["200_MA"] = df["Close"].rolling(window=200, min_periods=20).mean()
    df["RSI"] = _calculate_rsi(df["Close"])

    macd = _calculate_macd(df["Close"])
    bollinger = _calculate_bollinger(df["Close"])
    df = pd.concat([df, macd, bollinger], axis=1)

    df["Daily_Return"] = df["Close"].pct_change()

    table_name = normalize_ticker(ticker)
    if overwrite:
        with get_connection() as conn:
            df.to_sql(table_name, conn, if_exists="replace", index=False)

    return df
