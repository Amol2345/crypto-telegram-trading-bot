import csv
import os
from datetime import datetime

FILE = "signals_log.csv"

def log_signal(pair, timeframe, signal, entry, stop, tp, confidence):

    file_exists = os.path.isfile(FILE)

    with open(FILE, "a", newline="") as f:
        writer = csv.writer(f)

        if not file_exists:
            writer.writerow([
                "time",
                "pair",
                "timeframe",
                "signal",
                "entry",
                "stop_loss",
                "take_profit",
                "confidence",
                "status"      # NEW
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            pair,
            timeframe,
            signal,
            round(entry,2),
            round(stop,2),
            round(tp,2),
            confidence,
            "OPEN"          # NEW
        ])
