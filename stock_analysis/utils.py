def normalize_ticker(ticker: str) -> str:
    """
    Normalize a ticker symbol to a SQLite-friendly table name.
    """
    return ticker.replace(".", "_").replace("-", "_").upper()
