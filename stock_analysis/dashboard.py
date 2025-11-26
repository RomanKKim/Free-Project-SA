from datetime import date, timedelta
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# Ensure project root is on sys.path when launched via `streamlit run stock_analysis/dashboard.py`
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from stock_analysis.analysis import summarize_indicators  # noqa: E402
from stock_analysis.data import fetch_stock_data, load_stock_data  # noqa: E402
from stock_analysis.insights import generate_insights, give_suggestion  # noqa: E402
from stock_analysis.processing import clean_data  # noqa: E402
from stock_analysis.visualization import plot_price_and_trends, plot_rsi_macd  # noqa: E402


def _fetch_and_process(ticker: str, start: date, end: date) -> pd.DataFrame:
    fetch_stock_data(ticker, start, end)
    return clean_data(ticker)


def main():
    st.set_page_config(page_title="Stock Analysis Dashboard", layout="wide")
    st.title("Stock Analysis Dashboard")

    default_start = date.today() - timedelta(days=365 * 2)
    default_end = date.today()

    with st.sidebar:
        st.header("Inputs")
        ticker = st.text_input("Ticker (e.g., AAPL, TSLA)", "AAPL").strip()
        start_date = st.date_input("Start date", default_start)
        end_date = st.date_input("End date", default_end)
        rsi_buy = st.slider("RSI Buy threshold", 10, 50, 30)
        rsi_sell = st.slider("RSI Sell threshold", 50, 90, 70)
        run_button = st.button("Run Analysis")

    df = None
    if run_button and ticker:
        try:
            with st.spinner("Fetching and processing data..."):
                df = _fetch_and_process(ticker, start_date, end_date)
            st.success(f"Loaded {len(df)} rows for {ticker.upper()}")
        except Exception as exc:
            st.error(f"Could not load data: {exc}")
    elif ticker:
        df = load_stock_data(ticker)
        if df is not None:
            st.info(f"Using cached data for {ticker.upper()}. Press 'Run Analysis' to refresh.")

    if df is None or df.empty:
        st.stop()

    suggestion, details = give_suggestion(df, rsi_buy=rsi_buy, rsi_sell=rsi_sell)
    metrics = summarize_indicators(df)
    insights = generate_insights(ticker, df)

    cols = st.columns(3)
    cols[0].metric("Suggestion", suggestion, f"MA: {details['moving_average_signal']}")
    cols[1].metric("Price", f"{metrics['close']}", f"50 MA: {details['50_ma']}")
    cols[2].metric("RSI", details["latest_rsi"], f"Signal: {details['rsi_signal']}")

    st.subheader("Key Insights")
    bullet_lines = [
        f"**Trend**: {insights['trend']}",
        f"**P/E**: {insights['pe_ratio']}",
        f"**Volatility**: {insights['volatility']}",
        f"**Backtest**: {insights['backtest']}",
    ]
    st.markdown("\n".join(f"- {line}" for line in bullet_lines))

    st.markdown("**Suggestion Signals**")
    detail_lines = [
        f"- Moving average: `{details['moving_average_signal']}` (50 MA: {details['50_ma']}, 200 MA: {details['200_ma']})",
        f"- RSI: `{details['rsi_signal']}` (Latest: {details['latest_rsi']})",
    ]
    st.markdown("\n".join(detail_lines))

    st.subheader("Charts")
    price_fig = plot_price_and_trends(df, ticker)
    rsi_fig = plot_rsi_macd(df, ticker)
    st.plotly_chart(price_fig, use_container_width=True)
    st.plotly_chart(rsi_fig, use_container_width=True)

    st.subheader("Data Preview")
    st.dataframe(df.tail(20))
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", csv, file_name=f"{ticker}_data.csv", mime="text/csv")


if __name__ == "__main__":
    main()
