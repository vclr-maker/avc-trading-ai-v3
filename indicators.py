import pandas as pd
import numpy as np

def add_indicators(frame: pd.DataFrame) -> pd.DataFrame:
    df = frame.copy()
    close = df["Close"].astype(float)
    df["EMA20"] = close.ewm(span=20, adjust=False).mean()
    df["EMA50"] = close.ewm(span=50, adjust=False).mean()
    df["EMA200"] = close.ewm(span=200, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    df["RSI"] = 100 - 100 / (1 + rs)

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["MACD_SIGNAL"] = df["MACD"].ewm(span=9, adjust=False).mean()

    prev = close.shift(1)
    tr = pd.concat([
        df["High"] - df["Low"],
        (df["High"] - prev).abs(),
        (df["Low"] - prev).abs()
    ], axis=1).max(axis=1)
    df["ATR"] = tr.ewm(alpha=1/14, adjust=False).mean()

    mid = close.rolling(20).mean()
    std = close.rolling(20).std()
    df["BB_UPPER"] = mid + 2 * std
    df["BB_LOWER"] = mid - 2 * std
    return df.replace([np.inf, -np.inf], np.nan).dropna()

def build_signal(row):
    score = 0
    reasons = []

    if row["Close"] > row["EMA20"]:
        score += 1
        reasons.append("Fiyat EMA20 üzerinde")
    else:
        score -= 1
        reasons.append("Fiyat EMA20 altında")

    if row["EMA20"] > row["EMA50"]:
        score += 1
        reasons.append("EMA20, EMA50 üzerinde")
    else:
        score -= 1
        reasons.append("EMA20, EMA50 altında")

    if row["MACD"] > row["MACD_SIGNAL"]:
        score += 1
        reasons.append("MACD sinyal çizgisinin üzerinde")
    else:
        score -= 1
        reasons.append("MACD sinyal çizgisinin altında")

    if row["RSI"] >= 55:
        score += 1
        reasons.append("RSI alıcı momentumu gösteriyor")
    elif row["RSI"] <= 45:
        score -= 1
        reasons.append("RSI satıcı momentumu gösteriyor")

    label = "BUY" if score >= 3 else "SELL" if score <= -3 else "WAIT"
    return label, score, "; ".join(reasons)
