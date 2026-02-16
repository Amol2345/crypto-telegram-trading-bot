import os
import asyncio
import pandas as pd
from datetime import datetime

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

from main import analyze_pair
from performance import update_trade_results

# ======================
# LOAD ENV
# ======================
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# ======================
# CONFIG
# ======================
pairs = {
    "btc": "BTCUSDT",
    "eth": "ETHUSDT",
    "sol": "SOLUSDT",
    "xrp": "XRPUSDT"
}

timeframes_auto = ["5m", "15m"]
CONF_THRESHOLD = 70
CHECK_INTERVAL = 300   # seconds

# ======================
# START COMMAND
# ======================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Crypto Bot Running\n\n"
        "Manual example:\n"
        "btc 5m\n\n"
        "Commands:\n"
        "/stats → performance stats\n"
        "/today → today's signals"
    )

# ======================
# MANUAL SIGNAL REQUEST
# ======================
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text.lower().strip()
    parts = text.split()

    if len(parts) != 2:
        await update.message.reply_text("Example: btc 5m")
        return

    pair_key = parts[0]
    tf = parts[1]

    allowed_tf = ["5m","15m","1h","4h","1d"]

    if pair_key not in pairs:
        await update.message.reply_text("Use: btc eth sol xrp")
        return

    if tf not in allowed_tf:
        await update.message.reply_text("Timeframe: 5m 15m 1h 4h 1d")
        return

    try:
        result = analyze_pair(pairs[pair_key], tf)
        await update.message.reply_text(result)

    except Exception as e:
        await update.message.reply_text(f"Error: {str(e)}")

# ======================
# AUTO SIGNAL LOOP
# ======================
async def auto_signals(app):

    await asyncio.sleep(10)

    while True:
        try:

            # update trade outcomes
            update_trade_results()

            for p in pairs.values():
                for tf in timeframes_auto:

                    result = analyze_pair(p, tf)

                    # extract confidence
                    for line in result.split("\n"):
                        if "CONFIDENCE:" in line:
                            conf = int(
                                line.split(":")[1]
                                .replace("%","")
                                .strip()
                            )

                            if conf >= CONF_THRESHOLD:
                                await app.bot.send_message(
                                    chat_id=CHAT_ID,
                                    text="🔥 STRONG SIGNAL\n" + result
                                )
                            break

            await asyncio.sleep(CHECK_INTERVAL)

        except Exception as e:
            print("Auto loop error:", e)
            await asyncio.sleep(60)

# ======================
# STATS COMMAND
# ======================
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:
        df = pd.read_csv("signals_log.csv")

        closed = df[df["status"] != "OPEN"]
        wins = len(df[df["status"] == "WIN"])
        losses = len(df[df["status"] == "LOSS"])
        total = len(closed)

        if total > 0:
            winrate = round(wins/total*100,1)
        else:
            winrate = 0

        open_trades = len(df[df["status"] == "OPEN"])

        msg = (
            f"📊 BOT STATS\n\n"
            f"Closed trades: {total}\n"
            f"Wins: {wins}\n"
            f"Losses: {losses}\n"
            f"Winrate: {winrate}%\n"
            f"Open trades: {open_trades}"
        )

    except:
        msg = "No stats yet."

    await update.message.reply_text(msg)

# ======================
# TODAY COMMAND
# ======================
async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:
        df = pd.read_csv("signals_log.csv")

        today_str = datetime.now().strftime("%Y-%m-%d")
        df_today = df[df["time"].str.startswith(today_str)]

        if len(df_today) == 0:
            msg = "No signals today."
        else:
            wins = len(df_today[df_today["status"] == "WIN"])
            losses = len(df_today[df_today["status"] == "LOSS"])
            open_tr = len(df_today[df_today["status"] == "OPEN"])

            msg = (
                f"📅 TODAY'S SIGNALS\n\n"
                f"Total: {len(df_today)}\n"
                f"Wins: {wins}\n"
                f"Losses: {losses}\n"
                f"Open: {open_tr}"
            )

    except:
        msg = "No data yet."

    await update.message.reply_text(msg)

# ======================
# RUN BOT
# ======================
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("stats", stats))
app.add_handler(CommandHandler("today", today))
app.add_handler(MessageHandler(filters.TEXT, handle))

async def post_init(app):
    asyncio.create_task(auto_signals(app))

app.post_init = post_init

app.run_polling()
