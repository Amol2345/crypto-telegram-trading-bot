@echo off
title Crypto Telegram Bot (Auto Restart)

:loop
echo Starting bot...
python telegram_bot.py

echo Bot crashed. Restarting in 5 seconds...
timeout /t 5 >nul
goto loop
