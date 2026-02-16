from data_fetch import get_klines
from indicators import add_indicators
from strategy import generate_signal
from tracker import log_signal   # <-- NEW (signal tracking)


# mapping for local manual testing
pairs = {
    "1": "BTCUSDT",
    "2": "ETHUSDT",
    "3": "SOLUSDT",
    "4": "XRPUSDT"
}


def analyze_pair(pair, timeframe="15m"):
    """
    Fetch market data, calculate indicators,
    generate signal, log trade if valid,
    and return formatted text.
    """

    df = get_klines(pair, timeframe)
    df = add_indicators(df)

    # pass pair + timeframe to strategy (for HTF confirmation)
    signal, entry, stop, tp, conf, reasons = generate_signal(
        df, pair, timeframe
    )

    # ---------- NEW: LOG REAL SIGNALS ----------
    if signal in ["BUY", "SELL"]:
        try:
            log_signal(pair, timeframe, signal, entry, stop, tp, conf)
        except Exception as e:
            print("Logging error:", e)

    # ---------- FORMAT OUTPUT ----------
    text = f"""
PAIR: {pair.replace('USDT','/USDT')}
TIMEFRAME: {timeframe.upper()}
SIGNAL: {signal}
CONFIDENCE: {conf}%
ENTRY: {entry:.2f}
STOP LOSS: {stop:.2f}
TAKE PROFIT: {tp:.2f}
REASON:
- """ + "\n- ".join(reasons)

    return text


# ---------- LOCAL MANUAL RUN (optional) ----------
if __name__ == "__main__":

    print("Choose pair:")
    print("1 BTC")
    print("2 ETH")
    print("3 SOL")
    print("4 XRP")

    choice = input("Enter number: ")

    if choice in pairs:

        tf = input("Enter timeframe (5m / 15m / 1h / 4h / 1d): ")

        if tf.strip() == "":
            tf = "15m"

        result = analyze_pair(pairs[choice], tf)
        print(result)

    else:
        print("Invalid choice")
