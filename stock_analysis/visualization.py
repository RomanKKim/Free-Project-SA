import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plot_price_and_trends(df: pd.DataFrame, ticker: str):
    """
    Plot closing price with moving averages and Bollinger Bands (zoomable).
    """
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Close"],
            mode="lines",
            name="Close",
            line=dict(color="#1f77b4"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["50_MA"],
            mode="lines",
            name="50 MA",
            line=dict(color="#ff7f0e"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["200_MA"],
            mode="lines",
            name="200 MA",
            line=dict(color="#2ca02c"),
        )
    )

    if {"BB_Upper", "BB_Lower"}.issubset(df.columns):
        fig.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["BB_Upper"],
                mode="lines",
                name="BB Upper",
                line=dict(color="#c5d9ed"),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["BB_Lower"],
                mode="lines",
                name="BB Lower",
                line=dict(color="#c5d9ed"),
                fill="tonexty",
                fillcolor="rgba(197,217,237,0.3)",
            )
        )

    fig.update_layout(
        title=f"{ticker.upper()} Price & Trend Indicators",
        xaxis_title="Date",
        yaxis_title="Price",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def plot_rsi_macd(df: pd.DataFrame, ticker: str):
    """
    Plot RSI and MACD indicators for additional context (zoomable).
    """
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        subplot_titles=("RSI", "MACD"),
    )

    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["RSI"],
            mode="lines",
            name="RSI",
            line=dict(color="#9467bd"),
        ),
        row=1,
        col=1,
    )
    for level in (30, 70):
        fig.add_hline(y=level, line_dash="dash", line_color="gray", row=1, col=1)

    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["MACD"],
            mode="lines",
            name="MACD",
            line=dict(color="#8c564b"),
        ),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["MACD_Signal"],
            mode="lines",
            name="Signal",
            line=dict(color="#17becf"),
        ),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=df["Date"],
            y=df["MACD_Hist"],
            name="Histogram",
            marker_color="#17becf",
            opacity=0.4,
        ),
        row=2,
        col=1,
    )

    fig.update_layout(
        title=f"{ticker.upper()} RSI & MACD",
        hovermode="x unified",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="right", x=1),
    )
    fig.update_yaxes(title_text="RSI", row=1, col=1)
    fig.update_yaxes(title_text="MACD", row=2, col=1)
    return fig
