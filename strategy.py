from data_fetch import get_klines
from indicators import add_indicators


def get_trend(df):
    last = df.iloc[-1]

    if last.ema20 > last.ema50:
        return "UP"
    elif last.ema20 < last.ema50:
        return "DOWN"
    else:
        return "SIDE"


def generate_signal(df, pair=None, timeframe=None):

    last = df.iloc[-1]
    prev = df.iloc[-2]

    score = 0
    reasons = []

    # ==============================
    # 1️⃣ HIGHER TIMEFRAME FILTER
    # ==============================
    if timeframe in ["5m", "15m"] and pair:

        higher_tf = "1h"

        df_htf = get_klines(pair, higher_tf)
        df_htf = add_indicators(df_htf)

        higher_trend = get_trend(df_htf)

    else:
        higher_trend = get_trend(df)

    current_trend = get_trend(df)

    # ==============================
    # 2️⃣ TREND + HTF CONFIRMATION
    # ==============================
    if current_trend == "UP" and higher_trend == "UP":
        score += 2
        reasons.append("Trend aligned with 1H")

    elif current_trend == "DOWN" and higher_trend == "DOWN":
        score -= 2
        reasons.append("Trend aligned with 1H")

    else:
        reasons.append("Higher timeframe conflict")
        return "HOLD", last.close, last.close, last.close, 0, reasons

    # ==============================
    # 3️⃣ STRONGER RSI MOMENTUM
    # ==============================
    if current_trend == "UP" and prev.rsi < 50 and last.rsi > 50:
        score += 2
        reasons.append("RSI bullish cross above 50")

    if current_trend == "DOWN" and prev.rsi > 50 and last.rsi < 50:
        score -= 2
        reasons.append("RSI bearish cross below 50")

    # ==============================
    # 4️⃣ VOLUME CONFIRMATION
    # ==============================
    if last.volume > df.volume.tail(20).mean():
        score += 1
        reasons.append("Volume expansion")

    # ==============================
    # DECISION
    # ==============================
    if score >= 4:
        signal = "BUY"
    elif score <= -4:
        signal = "SELL"
    else:
        signal = "HOLD"

    entry = last.close

    # ==============================
    # 5️⃣ MARKET STRUCTURE STOP LOSS
    # ==============================
    recent_lows = df['low'].tail(10)
    recent_highs = df['high'].tail(10)

    if signal == "BUY":
        stop = recent_lows.min()
        tp = entry + (entry - stop) * 2  # 1:2 RR

    elif signal == "SELL":
        stop = recent_highs.max()
        tp = entry - (stop - entry) * 2

    else:
        stop = entry
        tp = entry

    confidence = min(abs(score) * 15, 95)

    return signal, entry, stop, tp, confidence, reasons
