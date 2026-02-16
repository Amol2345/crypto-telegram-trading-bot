import ta

def add_indicators(df):

    df['rsi'] = ta.momentum.RSIIndicator(df['close']).rsi()

    macd = ta.trend.MACD(df['close'])
    df['macd'] = macd.macd()
    df['macd_signal'] = macd.macd_signal()

    df['ema20'] = ta.trend.EMAIndicator(df['close'],20).ema_indicator()
    df['ema50'] = ta.trend.EMAIndicator(df['close'],50).ema_indicator()
    df['ema200'] = ta.trend.EMAIndicator(df['close'],200).ema_indicator()

    bb = ta.volatility.BollingerBands(df['close'])
    df['bb_high'] = bb.bollinger_hband()
    df['bb_low'] = bb.bollinger_lband()

    df['atr'] = ta.volatility.AverageTrueRange(
        df['high'], df['low'], df['close']
    ).average_true_range()

    return df
