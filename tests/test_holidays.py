"""The NSE holiday calendar, checked through the risk manager."""
from datetime import date, datetime

import pytest

import config
import risk_manager
from risk_manager import RiskManager


def _can_trade_at_11(monkeypatch, day):
    moment = datetime.fromisoformat(f"{day} 11:00")

    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment
    monkeypatch.setattr(risk_manager, "datetime", Fixed)
    return RiskManager(5000.0).can_trade(5000.0)[0]


# Weekdays on which NSE is closed
@pytest.mark.parametrize("day", [
    "2026-01-15", "2026-01-26", "2026-03-03", "2026-03-26", "2026-03-31",
    "2026-04-03", "2026-04-14", "2026-05-01", "2026-05-28", "2026-06-26",
    "2026-09-14", "2026-10-02", "2026-10-20", "2026-11-10", "2026-11-24",
    "2026-12-25",
    "2027-01-26", "2027-03-10", "2027-03-22", "2027-03-26", "2027-04-14",
    "2027-04-15", "2027-04-19", "2027-05-17", "2027-06-16", "2027-10-29",
])
def test_no_trading_on_holidays(monkeypatch, day):
    assert not _can_trade_at_11(monkeypatch, day)


# Trading days that an earlier version of the list had as holidays
@pytest.mark.parametrize("day", [
    "2026-02-19", "2026-04-10", "2026-08-27", "2026-10-21", "2026-11-05",
    "2026-11-20",
])
def test_trading_on_days_that_are_not_holidays(monkeypatch, day):
    assert _can_trade_at_11(monkeypatch, day)


def test_calendar_covers_the_current_year():
    year = str(date.today().year)
    assert any(day.startswith(year) for day in config.NSE_HOLIDAYS), (
        f"add the {year} holidays from NSE's circular to config.NSE_HOLIDAYS"
    )


def test_dates_are_valid_sorted_and_unique():
    days = [date.fromisoformat(day) for day in config.NSE_HOLIDAYS]
    assert days == sorted(set(days))
