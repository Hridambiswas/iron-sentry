"""Behaviour tests: each one runs the bot's code and checks what it does."""
import asyncio
import sqlite3
import time as clock
from datetime import datetime

import numpy as np
import pytest

import config
import risk_manager
from paper_trader import PaperTrader
from risk_manager import RiskManager
from zscore_engine import ZScoreEngine


# Signal ---------------------------------------------------------------------

@pytest.mark.parametrize("z, action", [
    (config.ZSCORE_STOP, "STOP"),
    (-config.ZSCORE_STOP, "STOP"),
    (config.ZSCORE_ENTRY, "ENTER_LONG_B"),
    (-config.ZSCORE_ENTRY, "ENTER_LONG_A"),
    (config.ZSCORE_EXIT, "EXIT"),
    (0.0, "EXIT"),
    ((config.ZSCORE_ENTRY + config.ZSCORE_EXIT) / 2, "HOLD"),
])
def test_action_at_each_threshold(z, action):
    assert ZScoreEngine("A", "B")._action(z) == action


def test_no_signal_until_the_window_is_full():
    engine = ZScoreEngine("A", "B", window=10)
    signals = [engine.update(100 + i % 3, 200 + i % 5) for i in range(10)]
    assert signals[:9] == [None] * 9
    assert signals[9] is not None


def test_hedge_ratio_recovers_a_known_relationship():
    rng = np.random.default_rng(0)
    returns_b = rng.normal(0, 0.01, 400)
    prices_b = 200 * np.exp(np.cumsum(returns_b))
    prices_a = 100 * np.exp(np.cumsum(1.5 * returns_b))
    engine = ZScoreEngine("A", "B", window=400)
    for a, b in zip(prices_a, prices_b):
        engine.update(a, b)
    assert engine._hedge_ratio() == pytest.approx(1.5, rel=0.01)


def test_flat_prices_do_not_divide_by_zero():
    engine = ZScoreEngine("A", "B", window=5)
    for _ in range(5):
        signal = engine.update(100.0, 200.0)
    assert signal.zscore == 0.0


# Risk -----------------------------------------------------------------------

def _at(monkeypatch, moment):
    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment
    monkeypatch.setattr(risk_manager, "datetime", Fixed)


OPEN_DAY = datetime(2026, 6, 10, 11, 0)


def test_trading_is_allowed_in_market_hours(monkeypatch):
    _at(monkeypatch, OPEN_DAY)
    assert RiskManager(5000.0).can_trade(5000.0) == (True, "OK")


@pytest.mark.parametrize("moment", [
    datetime(2026, 6, 10, 9, 14),
    datetime(2026, 6, 10, 15, 16),
    datetime(2026, 6, 10, 15, 31),
    datetime(2026, 1, 26, 11, 0),
])
def test_trading_is_blocked_outside_hours_and_on_holidays(monkeypatch, moment):
    _at(monkeypatch, moment)
    assert RiskManager(5000.0).can_trade(5000.0)[0] is False


@pytest.mark.parametrize("day, allowed", [
    (12, True),    # Friday
    (13, False),   # Saturday
    (14, False),   # Sunday
    (15, True),    # Monday
])
def test_trading_is_blocked_on_weekends(monkeypatch, day, allowed):
    _at(monkeypatch, datetime(2026, 6, day, 11, 0))
    assert RiskManager(5000.0).can_trade(5000.0)[0] is allowed


def test_drawdown_halts_the_day_and_stays_halted(monkeypatch):
    _at(monkeypatch, OPEN_DAY)
    risk = RiskManager(5000.0)
    limit = 5000.0 * (1 - config.MAX_DRAWDOWN_PCT)
    assert risk.can_trade(limit + 1)[0] is True
    assert risk.can_trade(limit)[0] is False
    assert risk.can_trade(5000.0)[0] is False, "a recovery must not lift the halt"
    risk.reset_daily(limit)
    assert risk.can_trade(limit)[0] is True


def test_rate_limiter_makes_the_next_order_wait():
    async def burst(n):
        risk = RiskManager(5000.0)
        start = clock.perf_counter()
        for _ in range(n):
            await risk.acquire_order_slot()
        return clock.perf_counter() - start

    assert asyncio.run(burst(config.MAX_ORDERS_PER_SEC)) < 0.5
    assert asyncio.run(burst(config.MAX_ORDERS_PER_SEC + 1)) > 0.9


def test_one_unfilled_leg_is_flagged():
    risk = RiskManager(5000.0)
    risk.register_leg("P", "A")
    risk.register_leg("P", "B")
    assert not risk.has_ghost_leg("P")
    risk.confirm_leg("P", "A")
    assert risk.has_ghost_leg("P")
    risk.confirm_leg("P", "B")
    assert not risk.has_ghost_leg("P")


# Paper fills ----------------------------------------------------------------

def test_fills_are_always_worse_than_the_quoted_price():
    trader = PaperTrader()
    slip = 100.0 * config.SLIPPAGE_BPS / 10_000
    assert trader._simulate_fill(100.0, "BUY") == pytest.approx(100.0 + slip)
    assert trader._simulate_fill(100.0, "SELL") == pytest.approx(100.0 - slip)


def test_a_leg_never_exceeds_the_position_limit():
    trader = PaperTrader()
    order = asyncio.run(trader.place_order("SAIL", "BUY", 130.0, "SAIL_NMDC", "A"))
    assert order.qty * order.price <= config.STARTING_CAPITAL * config.MAX_POSITION_PCT


def test_round_trip_at_the_same_price_costs_only_slippage():
    trader = PaperTrader()

    async def trip():
        a = await trader.place_order("SAIL", "BUY", 130.0, "SAIL_NMDC", "A")
        b = await trader.place_order("NMDC", "SELL", 70.0, "SAIL_NMDC", "B")
        pnl = await trader.close_pair("SAIL_NMDC", {"SAIL": 130.0, "NMDC": 70.0})
        return a, b, pnl

    a, b, pnl = asyncio.run(trip())
    traded = 2 * (a.qty * 130.0 + b.qty * 70.0)
    assert pnl == pytest.approx(-traded * config.SLIPPAGE_BPS / 10_000, abs=0.01)
    assert trader.positions == {}
    assert trader.get_equity() == pytest.approx(config.STARTING_CAPITAL + pnl, abs=0.01)


def test_every_fill_is_saved():
    trader = PaperTrader()
    asyncio.run(trader.place_order("SAIL", "BUY", 130.0, "SAIL_NMDC", "A"))
    rows = sqlite3.connect(config.DB_PATH).execute("SELECT symbol, side FROM trades").fetchall()
    assert rows == [("SAIL", "BUY")]


def test_paper_trading_is_on():
    assert config.PAPER_TRADING is True
