import pandas as pd
import yfinance as yf
import streamlit as st

ASSETS = {
    "Altın (GC=F)": "GC=F",
    "Gümüş (SI=F)": "SI=F",
    "WTI Petrol (CL=F)": "CL=F",
    "Brent Petrol (BZ=F)": "BZ=F",
}

@st.cache_data(ttl=300, show_spinner=False)
def download_market_data(symbol: str, timeframe: str, lookback: str):
    intervals = {"15 Dakika": "15m", "1 Saat": "1h", "Günlük": "1d"}
    periods = {"1 Ay": "1mo", "3 Ay": "3mo", "6 Ay": "6mo", "1 Yıl": "1y"}
    interval = intervals[timeframe]
    period = periods[lookback]
    note = "Kaynak: Yahoo Finance vadeli işlem sembolleri; broker CFD kotasyonu değildir."

    if interval == "15m":
        period = "1mo"
        note += " 15 dakikalık veri geçmişi sağlayıcı tarafından sınırlandırılır."
    elif interval == "1h" and period in ("6mo", "1y"):
        period = "3mo"
        note += " Saatlik veri geçmişi sağlayıcı tarafından sınırlandırılır."

    try:
        frame = yf.download(
            symbol, period=period, interval=interval,
            auto_adjust=True, progress=False, threads=False
        )
        if frame is None or frame.empty:
            return pd.DataFrame(), note + " Veri sağlayıcı boş sonuç döndürdü."
        if isinstance(frame.columns, pd.MultiIndex):
            frame.columns = frame.columns.get_level_values(0)
        required = ["Open", "High", "Low", "Close"]
        if not all(c in frame.columns for c in required):
            return pd.DataFrame(), note + " OHLC alanları eksik."
        return frame[required].dropna(), note
    except Exception as exc:
        return pd.DataFrame(), note + f" Veri hatası: {type(exc).__name__}"
