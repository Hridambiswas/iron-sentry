# config.py — Iron-Sentry Central Configuration
# Author: Hridam Biswas | Project: Iron-Sentry

import os
from typing import List, Tuple
from dotenv import load_dotenv

load_dotenv()

# ─── Telegram ────────────────────────────────────────────────────────────────
TELEGRAM_TOKEN    = os.environ["TELEGRAM_TOKEN"]
TELEGRAM_CHAT_ID  = os.environ["TELEGRAM_CHAT_ID"]
HEARTBEAT_INTERVAL_SEC = 900   # 15 min

# ─── Trading Mode ────────────────────────────────────────────────────────────
PAPER_TRADING = True           # Flip to False only after Dhan account is live
STARTING_CAPITAL = 5000.0      # INR

# ─── Pairs ───────────────────────────────────────────────────────────────────
# Delivery pairs — both statistically cointegrated (ADF p=0.01, 60-day window)
# All stocks under ₹450 so ₹1,750/leg buys multiple shares
PAIRS: List[Tuple[str, str]] = [
    ("SAIL",  "NMDC"),        # Metal/Mining PSU — corr 0.90+
    ("NTPC",  "POWERGRID"),   # Power PSU — corr 0.90+
]

# ─── Z-Score Engine ──────────────────────────────────────────────────────────
ZSCORE_WINDOW       = 20       # 20 daily bars = ~4 weeks of trading history
ZSCORE_ENTRY        = 1.5      # open position
ZSCORE_EXIT         = 0.5      # close position (mean reversion) — z within ±0.5 = near-zero spread
ZSCORE_STOP         = 4.0      # emergency exit — spread blowing out

# ─── Risk ────────────────────────────────────────────────────────────────────
MAX_POSITION_PCT    = 0.35     # 35% per leg = ₹1,750 on ₹5,000 capital
MAX_DRAWDOWN_PCT    = 0.10     # halt at 10% daily drawdown (₹500 on ₹5,000)
LEVERAGE            = 1.0      # Month 1-2: no leverage
ORDER_TYPE          = "LIMIT"  # limit orders ONLY (no market orders)
SLIPPAGE_BPS        = 5        # paper-trade assumption: 5 basis points

# ─── API Rate Limit ──────────────────────────────────────────────────────────
MAX_ORDERS_PER_SEC  = 8        # stay under Dhan's 10/sec hard limit

# ─── Database ────────────────────────────────────────────────────────────────
DB_PATH = "iron_sentry.db"

# ─── Logging ─────────────────────────────────────────────────────────────────
LOG_FILE = "iron_sentry.log"

# ─── Market Hours (IST = UTC+5:30) ───────────────────────────────────────────
MARKET_OPEN_IST  = "09:15"
MARKET_CLOSE_IST = "15:30"
LAST_ENTRY_TIME  = "15:15"   # no new positions after this
FORCE_CLOSE_TIME = "15:15"   # force-close all pairs before weekend

# ─── Execution Safety ────────────────────────────────────────────────────────
MAX_PRICE_AGE_SEC      = 30    # reject stale ticks older than 30 seconds
MIN_PROFIT_THRESHOLD   = 0.002 # 0.2% minimum — delivery cost is only 0.1%, this gives 2x buffer
MAX_CONCURRENT_PAIRS   = 1     # 1 pair at a time — preserves capital, avoid correlated blowups
DAILY_MIN_TRADES       = 1     # minimum trades per trading day
FORCED_ENTRY_TIME      = "14:00"  # force-entry cutoff if no trades by this time (IST)

# ─── NSE Holidays ────────────────────────────────────────────────────────────
# Capital market segment, as published by NSE, including days that fall on a
# weekend. NSE publishes the next year's list in December and can add days later.
NSE_HOLIDAYS: List[str] = [
    # 2026: circular NSE/CMTR/71775, same dates as
    # https://nsearchives.nseindia.com/content/circulars/FAOP71777.pdf
    # 15 January was added by
    # https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf
    "2026-01-15",  # Municipal elections in Maharashtra
    "2026-01-26",  # Republic Day
    "2026-02-15",  # Mahashivratri
    "2026-03-03",  # Holi
    "2026-03-21",  # Id-Ul-Fitr
    "2026-03-26",  # Ram Navami
    "2026-03-31",  # Mahavir Jayanti
    "2026-04-03",  # Good Friday
    "2026-04-14",  # Dr. Ambedkar Jayanti
    "2026-05-01",  # Maharashtra Day
    "2026-05-28",  # Bakri Id
    "2026-06-26",  # Muharram
    "2026-08-15",  # Independence Day
    "2026-09-14",  # Ganesh Chaturthi
    "2026-10-02",  # Gandhi Jayanti
    "2026-10-20",  # Dussehra
    "2026-11-08",  # Diwali (Laxmi Pujan)
    "2026-11-10",  # Diwali (Balipratipada)
    "2026-11-24",  # Guru Nanak Jayanti
    "2026-12-25",  # Christmas
    # 2027: https://nsearchives.nseindia.com/content/circulars/CMTR78111.pdf
    "2027-01-26",  # Republic Day
    "2027-03-06",  # Mahashivratri
    "2027-03-10",  # Id-Ul-Fitr
    "2027-03-22",  # Holi
    "2027-03-26",  # Good Friday
    "2027-04-14",  # Dr. Ambedkar Jayanti
    "2027-04-15",  # Ram Navami
    "2027-04-19",  # Mahavir Jayanti
    "2027-05-01",  # Maharashtra Day
    "2027-05-17",  # Bakri Id
    "2027-06-16",  # Muharram
    "2027-08-15",  # Independence Day
    "2027-09-04",  # Ganesh Chaturthi
    "2027-10-02",  # Gandhi Jayanti
    "2027-10-09",  # Dussehra
    "2027-10-29",  # Diwali (Laxmi Pujan)
    "2027-10-30",  # Diwali (Balipratipada)
    "2027-11-14",  # Guru Nanak Jayanti
    "2027-12-25",  # Christmas
]
