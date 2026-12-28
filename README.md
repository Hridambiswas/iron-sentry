# Iron-Sentry

A pairs trading bot for the National Stock Exchange of India. It watches two pairs of related stocks, trades when their prices drift unusually far apart, and closes when they come back together.

**Status: paper trading only.** Fills are simulated on delayed prices from yfinance. No real money is traded, and no profit figures are published here.

## How it trades

| | |
|---|---|
| Pairs | SAIL / NMDC and NTPC / POWERGRID |
| Signal | Z-score of the spread over 20 daily bars, with an OLS hedge ratio on returns |
| Enter | Z-score beyond ±1.5 |
| Exit | Z-score back within ±0.5 |
| Emergency exit | Z-score beyond ±4 |
| Capital | ₹5,000 simulated, up to 35% per leg, one pair at a time, no leverage |
| Fill model | Limit orders with 5 basis points of slippage |

If nothing has triggered by 14:00 IST, the bot opens the pair with the largest z-score anyway. This keeps the whole system exercised every day during paper trading. It is not a trading edge.

Every setting is in [`config.py`](config.py).

## What stops it going wrong

| Guard | What it does |
|---|---|
| Drawdown halt | Stops all trading for the day when losses pass the limit |
| Failed leg alert | If only one side of a pair fills, sends an alert. It does not unwind the other side automatically yet |
| Rate limiter | Keeps order requests under the broker's limit |
| Market hours | Blocks orders outside 09:15 to 15:30 IST, on weekends and on NSE holidays |
| Watchdog | A separate process that restarts the bot and checks memory, disk, database and network |
| Telegram | Trade alerts and a heartbeat every 15 minutes |

## Code

```
main.py               async loop, one worker per pair
zscore_engine.py      hedge ratio, z-score and signals
risk_manager.py       halts, rate limits, unfilled leg tracking
paper_trader.py       simulated fills, positions, SQLite trade log
telegram_bot.py       alerts and heartbeat
watchdog_monitor.py   health checks and restarts
test_suite.py         24 setup checks
tests/                behaviour tests
```

## Run it

Needs Python 3.11 or newer.

```bash
git clone https://github.com/Hridambiswas/iron-sentry.git
cd iron-sentry
pip install -r requirements.txt
```

Create a `.env` file:

```
TELEGRAM_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

```bash
python test_suite.py         # setup checks
python -m pytest tests       # behaviour tests, needs pytest
python main.py               # the bot
python watchdog_monitor.py   # in a second terminal
```

## License

[MIT](LICENSE). This is a learning project, not financial advice.
