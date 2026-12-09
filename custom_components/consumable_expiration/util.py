from __future__ import annotations

import calendar
import datetime as dt
from typing import Any, TYPE_CHECKING, Dict

from .const import (
    CONF_DURATION_DAYS, CONF_START_DATE, CONF_EXPIRY_DATE_OVERRIDE,
    CONF_SCHEDULE, CONF_MONTH_DAY, CONF_WEEKDAY, CONF_WEEK_ORDINAL,
    SCHEDULE_INTERVAL, SCHEDULE_MONTH_DAY, SCHEDULE_MONTH_WEEKDAY,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry


def merge_entry_options(entry: "ConfigEntry", **updates: Any) -> Dict[str, Any]:
    """Return updated options preserving existing values.

    Ensures that required option fields like duration and start date are
    retained when only a subset of options are provided during an update.
    """
    options: Dict[str, Any] = dict(getattr(entry, "options", {}))
    data = getattr(entry, "data", {})

    if CONF_DURATION_DAYS not in options and CONF_DURATION_DAYS in data:
        options[CONF_DURATION_DAYS] = data[CONF_DURATION_DAYS]
    if CONF_START_DATE not in options and CONF_START_DATE in data:
        options[CONF_START_DATE] = data[CONF_START_DATE]

    options.update(updates)
    return options


def scheduled_due_date(options: dict[str, Any]) -> dt.date:
    """Return the first scheduled date strictly after the replacement date."""
    start = dt.date.fromisoformat(options[CONF_START_DATE])
    schedule = options.get(CONF_SCHEDULE, SCHEDULE_INTERVAL)
    if schedule == SCHEDULE_INTERVAL:
        return start + dt.timedelta(days=int(options[CONF_DURATION_DAYS]))
    if schedule not in (SCHEDULE_MONTH_DAY, SCHEDULE_MONTH_WEEKDAY):
        raise ValueError(f"Unknown schedule: {schedule}")

    year, month = start.year, start.month
    for _ in range(2):
        last_day = calendar.monthrange(year, month)[1]
        if schedule == SCHEDULE_MONTH_DAY:
            due = dt.date(year, month, min(int(options.get(CONF_MONTH_DAY, 1)), last_day))
        else:
            weekday = int(options.get(CONF_WEEKDAY, 0))
            ordinal = int(options.get(CONF_WEEK_ORDINAL, 1))
            if ordinal == -1:
                last = dt.date(year, month, last_day)
                due = last - dt.timedelta(days=(last.weekday() - weekday) % 7)
            else:
                first = dt.date(year, month, 1)
                due = first + dt.timedelta(
                    days=(weekday - first.weekday()) % 7 + 7 * (ordinal - 1)
                )
        if due > start:
            return due
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    raise ValueError("No matching monthly date")


def due_date(options: dict[str, Any]) -> dt.date:
    """Apply a one-cycle expiry override without changing replacement history."""
    override = options.get(CONF_EXPIRY_DATE_OVERRIDE)
    return dt.date.fromisoformat(override) if override else scheduled_due_date(options)
