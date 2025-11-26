from datetime import date
from typing import Optional

import pandas as pd
import yfinance as yf

from stock_analysis.database import get_connection
from stock_analysis.utils import normalize_ticker


def _flatten_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flatten potential MultiIndex columns returned by yfinance.
    """
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0] if col[0] != "" else "Date" for col in df.columns]
    return df


def fetch_stock_data(ticker: str, start_date: date, end_date: date) -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a ticker and persist it to SQLite.
    """
    df = yf.download(
        ticker,
        start=start_date,
        end=end_date,
        progress=False,
        group_by="column",
        auto_adjust=False,
    )
    if df.empty:
        raise ValueError(f"No data returned for ticker {ticker} in range {start_date} -> {end_date}.")

    df = _flatten_columns(df)
    df.index = df.index.tz_localize(None) if hasattr(df.index, "tz_localize") else df.index
    df.reset_index(inplace=True)

    if "index" in df.columns and "Date" not in df.columns:
        df.rename(columns={"index": "Date"}, inplace=True)
    elif "Date" not in df.columns:
        df.rename(columns={df.columns[0]: "Date"}, inplace=True)

    df["Date"] = pd.to_datetime(df["Date"])

    table_name = normalize_ticker(ticker)
    with get_connection() as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)
    return df


def load_stock_data(ticker: str) -> Optional[pd.DataFrame]:
    """
    Load previously stored stock data from SQLite.
    """
    table_name = normalize_ticker(ticker)
    with get_connection() as conn:
        query = f'SELECT * FROM "{table_name}"'
        try:
            df = pd.read_sql(query, conn, parse_dates=["Date"])
        except Exception:
            return None
    return df
