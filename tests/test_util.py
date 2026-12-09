import sys
from pathlib import Path
import types
import datetime as dt

import pytest


@pytest.fixture(autouse=True)
def integration_package(monkeypatch):
    package = types.ModuleType("consumable_expiration")
    package.__path__ = [
        str(Path(__file__).resolve().parents[1] / "custom_components" / "consumable_expiration")
    ]
    monkeypatch.setitem(sys.modules, "consumable_expiration", package)


def test_merge_entry_options_preserves_fields(monkeypatch):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components"))
    from consumable_expiration.util import merge_entry_options
    from consumable_expiration.const import CONF_DURATION_DAYS, CONF_START_DATE

    class ConfigEntry:
        def __init__(self):
            self.data = {}
            self.options = {CONF_DURATION_DAYS: 30, CONF_START_DATE: "2024-01-01"}

    entry = ConfigEntry()
    new_options = merge_entry_options(entry, **{CONF_START_DATE: "2024-02-01"})
    assert new_options[CONF_DURATION_DAYS] == 30
    assert new_options[CONF_START_DATE] == "2024-02-01"


def test_merge_entry_options_uses_data(monkeypatch):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components"))
    from consumable_expiration.util import merge_entry_options
    from consumable_expiration.const import CONF_DURATION_DAYS, CONF_START_DATE

    class ConfigEntry:
        def __init__(self):
            self.data = {CONF_DURATION_DAYS: 45, CONF_START_DATE: "2024-03-01"}
            self.options = {}

    entry = ConfigEntry()
    new_options = merge_entry_options(entry, **{CONF_START_DATE: "2024-04-01"})
    assert new_options[CONF_DURATION_DAYS] == 45
    assert new_options[CONF_START_DATE] == "2024-04-01"


@pytest.mark.parametrize(
    "options,expected",
    [
        ({"start_date": "2024-01-01", "duration_days": 14}, "2024-01-15"),
        ({"start_date": "2024-01-01", "schedule": "monthly_day", "month_day": 1}, "2024-02-01"),
        ({"start_date": "2024-12-31", "schedule": "monthly_day", "month_day": 1}, "2025-01-01"),
        ({"start_date": "2024-02-01", "schedule": "monthly_day", "month_day": 31}, "2024-02-29"),
        ({"start_date": "2025-02-01", "schedule": "monthly_day", "month_day": 31}, "2025-02-28"),
        ({"start_date": "2024-01-01", "schedule": "monthly_weekday",
          "week_ordinal": 2, "weekday": 2}, "2024-01-10"),
        ({"start_date": "2024-01-10", "schedule": "monthly_weekday",
          "week_ordinal": 2, "weekday": 2}, "2024-02-14"),
        ({"start_date": "2024-02-01", "schedule": "monthly_weekday",
          "week_ordinal": -1, "weekday": 3}, "2024-02-29"),
        ({"start_date": "2024-02-29", "schedule": "monthly_weekday",
          "week_ordinal": -1, "weekday": 3}, "2024-03-28"),
        ({"start_date": "2024-01-01", "duration_days": 14,
          "expiry_date_override": "2024-01-05"}, "2024-01-05"),
        ({"start_date": "2024-01-01", "schedule": "monthly_day", "month_day": 1,
          "expiry_date_override": "2024-01-05"}, "2024-01-05"),
    ],
)
def test_due_date(options, expected):
    from consumable_expiration.util import due_date

    assert due_date(options) == dt.date.fromisoformat(expected)
