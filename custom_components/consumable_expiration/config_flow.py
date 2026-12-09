from __future__ import annotations

import datetime as dt
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector

from .const import (
    DOMAIN, CONF_NAME, CONF_ITEM_TYPE, CONF_DURATION_DAYS, CONF_START_DATE,
    CONF_EXPIRY_DATE_OVERRIDE, CONF_ICON, DEFAULT_ICON_MAP, CONF_SCHEDULE,
    CONF_MONTH_DAY, CONF_WEEKDAY, CONF_WEEK_ORDINAL, SCHEDULE_INTERVAL,
    SCHEDULE_MONTH_DAY, SCHEDULE_MONTH_WEEKDAY,
)
from .util import merge_entry_options, scheduled_due_date


def _defaults(entry: config_entries.ConfigEntry | None = None) -> dict[str, Any]:
    values = {
        CONF_NAME: "", CONF_DURATION_DAYS: 90,
        CONF_START_DATE: dt.date.today().isoformat(),
        CONF_SCHEDULE: SCHEDULE_INTERVAL, CONF_MONTH_DAY: 1,
        CONF_WEEKDAY: "0", CONF_WEEK_ORDINAL: "1",
    }
    if entry is not None:
        values.update(entry.data)
        values.update(entry.options)
    values[CONF_WEEKDAY] = str(values[CONF_WEEKDAY])
    values[CONF_WEEK_ORDINAL] = str(values[CONF_WEEK_ORDINAL])
    return values


def _schema(values: dict[str, Any]) -> vol.Schema:
    def optional(key):
        value = values.get(key)
        if key == CONF_EXPIRY_DATE_OVERRIDE and value is not None:
            return vol.Optional(key, description={"suggested_value": value})
        return vol.Optional(key, default=value) if value is not None else vol.Optional(key)

    def select(options, custom=False):
        return selector.SelectSelector(selector.SelectSelectorConfig(
            options=options, mode=selector.SelectSelectorMode.DROPDOWN,
            custom_value=custom,
        ))

    def number(minimum, maximum):
        return selector.NumberSelector(selector.NumberSelectorConfig(
            min=minimum, max=maximum, step=1, mode=selector.NumberSelectorMode.BOX,
        ))

    return vol.Schema({
        vol.Required(CONF_NAME, default=values[CONF_NAME]): selector.TextSelector(),
        optional(CONF_ITEM_TYPE): select(sorted(DEFAULT_ICON_MAP), custom=True),
        optional(CONF_ICON): selector.IconSelector(),
        optional(CONF_SCHEDULE): select([
            {"value": SCHEDULE_INTERVAL, "label": "Every N days"},
            {"value": SCHEDULE_MONTH_DAY, "label": "Day of each month"},
            {"value": SCHEDULE_MONTH_WEEKDAY, "label": "Weekday of each month"},
        ]),
        optional(CONF_DURATION_DAYS): number(1, 1825),
        optional(CONF_MONTH_DAY): number(1, 31),
        optional(CONF_WEEK_ORDINAL): select([
            {"value": str(value), "label": label}
            for value, label in [(1, "First"), (2, "Second"), (3, "Third"),
                                 (4, "Fourth"), (-1, "Last")]
        ]),
        optional(CONF_WEEKDAY): select([
            {"value": str(value), "label": label}
            for value, label in enumerate([
                "Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                "Saturday", "Sunday",
            ])
        ]),
        optional(CONF_START_DATE): selector.DateSelector(),
        optional(CONF_EXPIRY_DATE_OVERRIDE): selector.DateSelector(),
    })


def _normalize(
    user_input: dict[str, Any], values: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any], dict[str, str]]:
    merged = values | {key: value for key, value in user_input.items() if value is not None}
    errors: dict[str, str] = {}
    name = merged[CONF_NAME].strip()
    if not name:
        errors[CONF_NAME] = "invalid_name"
    item_type = merged.get(CONF_ITEM_TYPE)
    if item_type:
        item_type = item_type.strip()
    data = {
        CONF_NAME: name, CONF_ITEM_TYPE: item_type,
        CONF_ICON: merged.get(CONF_ICON) or DEFAULT_ICON_MAP.get(
            (item_type or name).lower()
        ),
    }
    options = {
        key: merged[key] for key in (
            CONF_SCHEDULE, CONF_DURATION_DAYS, CONF_MONTH_DAY,
            CONF_WEEKDAY, CONF_WEEK_ORDINAL, CONF_START_DATE,
        )
    }
    options[CONF_EXPIRY_DATE_OVERRIDE] = None
    for key, minimum, maximum in (
        (CONF_DURATION_DAYS, 1, 1825), (CONF_MONTH_DAY, 1, 31),
        (CONF_WEEKDAY, 0, 6), (CONF_WEEK_ORDINAL, -1, 4),
    ):
        try:
            value = float(options[key])
            if not value.is_integer() or not minimum <= value <= maximum:
                raise ValueError
            options[key] = int(value)
            if key == CONF_WEEK_ORDINAL and value == 0:
                raise ValueError
        except (ValueError, TypeError, OverflowError):
            errors[key] = "invalid_duration" if key == CONF_DURATION_DAYS else "invalid_schedule"
    if options[CONF_SCHEDULE] not in (
        SCHEDULE_INTERVAL, SCHEDULE_MONTH_DAY, SCHEDULE_MONTH_WEEKDAY,
    ):
        errors[CONF_SCHEDULE] = "invalid_schedule"
    # An omitted/cleared override returns this consumable to its normal schedule.
    for key, value in (
        (CONF_START_DATE, merged[CONF_START_DATE]),
        (CONF_EXPIRY_DATE_OVERRIDE, user_input.get(CONF_EXPIRY_DATE_OVERRIDE)),
    ):
        if key == CONF_EXPIRY_DATE_OVERRIDE and not value:
            continue
        try:
            options[key] = dt.date.fromisoformat(str(value)).isoformat()
        except (ValueError, TypeError):
            errors[key] = "invalid_date"
    if not errors:
        try:
            scheduled_due_date(options)
        except (ValueError, OverflowError):
            errors[CONF_START_DATE] = "invalid_date"
    return data, options, errors


class ConsumableConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        values = _defaults()
        errors = {}
        if user_input is not None:
            data, options, errors = _normalize(user_input, values)
            if not errors:
                return self.async_create_entry(title=data[CONF_NAME], data=data, options=options)
            values.update(user_input)
            values[CONF_EXPIRY_DATE_OVERRIDE] = user_input.get(CONF_EXPIRY_DATE_OVERRIDE)
        return self.async_show_form(step_id="user", data_schema=_schema(values), errors=errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        entry = self._get_reconfigure_entry()
        values = _defaults(entry)
        errors = {}
        if user_input is not None:
            data, options, errors = _normalize(user_input, values)
            if not errors:
                self.hass.config_entries.async_update_entry(
                    entry, title=data[CONF_NAME], data={**entry.data, **data},
                    options=merge_entry_options(entry, **options),
                )
                return self.async_abort(reason="reconfigure_successful")
            values.update(user_input)
            values[CONF_EXPIRY_DATE_OVERRIDE] = user_input.get(CONF_EXPIRY_DATE_OVERRIDE)
        return self.async_show_form(
            step_id="reconfigure", data_schema=_schema(values), errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return ConsumableOptionsFlowHandler(config_entry)


class ConsumableOptionsFlowHandler(config_entries.OptionsFlow):
    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        # OptionsFlow.config_entry is a read-only property in current Home Assistant.
        self._entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        values = _defaults(self._entry)
        errors = {}
        if user_input is not None:
            data, options, errors = _normalize(user_input, values)
            if not errors:
                self.hass.config_entries.async_update_entry(
                    self._entry, title=data[CONF_NAME], data={**self._entry.data, **data},
                )
                return self.async_create_entry(title="", data=merge_entry_options(
                    self._entry, **options,
                ))
            values.update(user_input)
            values[CONF_EXPIRY_DATE_OVERRIDE] = user_input.get(CONF_EXPIRY_DATE_OVERRIDE)
        return self.async_show_form(step_id="init", data_schema=_schema(values), errors=errors)
