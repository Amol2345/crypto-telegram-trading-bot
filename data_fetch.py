from binance.client import Client
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

client = Client(
    os.getenv("BINANCE_API_KEY"),
    os.getenv("BINANCE_SECRET")
)

def get_klines(symbol="BTCUSDT", interval="1h", limit=300):

    klines = client.get_klines(
        symbol=symbol,
        interval=interval,
        limit=limit
    )

    df = pd.DataFrame(klines, columns=[
        'time','open','high','low','close','volume',
        '_','_','_','_','_','_'
    ])

    df = df[['time','open','high','low','close','volume']]
    df[['open','high','low','close','volume']] = df[['open','high','low','close','volume']].astype(float)

    return df
