import pandas as pd
from data_fetch import get_klines

FILE = "signals_log.csv"

def update_trade_results():

    try:
        df = pd.read_csv(FILE)

    except:
        return

    updated = False

    for i,row in df.iterrows():

        if row["status"] != "OPEN":
            continue

        pair = row["pair"]
        tf = row["timeframe"]

        # get latest price
        market = get_klines(pair, tf, limit=2)
        current_price = market.iloc[-1]["close"]

        if row["signal"] == "BUY":

            if current_price >= row["take_profit"]:
                df.at[i,"status"] = "WIN"
                updated = True

            elif current_price <= row["stop_loss"]:
                df.at[i,"status"] = "LOSS"
                updated = True

        elif row["signal"] == "SELL":

            if current_price <= row["take_profit"]:
                df.at[i,"status"] = "WIN"
                updated = True

            elif current_price >= row["stop_loss"]:
                df.at[i,"status"] = "LOSS"
                updated = True

    if updated:
        df.to_csv(FILE, index=False)
