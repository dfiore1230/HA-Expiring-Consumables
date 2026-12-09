import datetime as dt
import importlib
import sys
import types
from pathlib import Path

import pytest


@pytest.fixture
def sensor_module(monkeypatch):
    package = types.ModuleType("consumable_expiration")
    package.__path__ = [
        str(Path(__file__).resolve().parents[1] / "custom_components" / "consumable_expiration")
    ]
    monkeypatch.setitem(sys.modules, "consumable_expiration", package)
    modules = {
        name: types.ModuleType(name) for name in [
            "homeassistant", "homeassistant.components",
            "homeassistant.components.sensor", "homeassistant.components.sensor.const",
            "homeassistant.config_entries", "homeassistant.core",
            "homeassistant.helpers", "homeassistant.helpers.entity",
            "homeassistant.helpers.entity_platform", "homeassistant.helpers.event",
            "homeassistant.util", "homeassistant.util.dt",
        ]
    }

    class SensorEntity:
        entity_id = None

    modules["homeassistant.components.sensor"].SensorEntity = SensorEntity
    modules["homeassistant.components.sensor.const"].SensorStateClass = types.SimpleNamespace(
        MEASUREMENT="measurement"
    )
    modules["homeassistant.config_entries"].ConfigEntry = object
    modules["homeassistant.core"].HomeAssistant = object
    modules["homeassistant.core"].callback = lambda fn: fn
    modules["homeassistant.helpers.entity"].DeviceInfo = dict
    modules["homeassistant.helpers.entity_platform"].AddEntitiesCallback = object
    modules["homeassistant.helpers.event"].async_track_time_change = lambda *a, **k: None
    modules["homeassistant.util.dt"].now = lambda: dt.datetime(2024, 1, 15, 12)
    modules["homeassistant.util"].dt = modules["homeassistant.util.dt"]
    for name, module in modules.items():
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.delitem(sys.modules, "consumable_expiration.sensor", raising=False)
    return importlib.import_module("consumable_expiration.sensor")


@pytest.mark.parametrize(
    "options,remaining,due,percent,expired",
    [
        ({"duration_days": 30}, 16, "2024-01-31", 46.7, False),
        ({"duration_days": 14}, 0, "2024-01-15", 100.0, True),
        ({"schedule": "monthly_day", "month_day": 1}, 17, "2024-02-01", 45.2, False),
        ({"schedule": "monthly_weekday", "week_ordinal": 2, "weekday": 2},
         0, "2024-01-10", 100.0, True),
        ({"duration_days": 30, "expiry_date_override": "2024-01-20"},
         5, "2024-01-20", 73.7, False),
        ({"duration_days": 30, "expiry_date_override": "2023-12-31"},
         0, "2023-12-31", 100.0, True),
    ],
)
def test_sensor_uses_schedule_and_keeps_overdue_items_expired(
    sensor_module, options, remaining, due, percent, expired
):
    entry = types.SimpleNamespace(
        entry_id="test", data={},
        options={"start_date": "2024-01-01", **options},
    )
    hass = types.SimpleNamespace(data={sensor_module.DOMAIN: {"entity_map": {}}})
    sensor = sensor_module.ConsumableExpirationSensor(hass, entry)
    assert sensor.native_value == remaining
    attrs = sensor.extra_state_attributes
    assert attrs["due_date"] == due
    assert attrs["percent_used"] == percent
    assert attrs["expired"] is expired
    assert attrs["start_date"] == "2024-01-01"


def test_sensor_reports_invalid_schedule(sensor_module, caplog):
    entry = types.SimpleNamespace(
        entry_id="test", data={},
        options={"start_date": "invalid", "duration_days": 14},
    )
    hass = types.SimpleNamespace(data={sensor_module.DOMAIN: {"entity_map": {}}})
    sensor = sensor_module.ConsumableExpirationSensor(hass, entry)
    assert sensor.native_value is None
    assert "Invalid schedule for consumable test" in caplog.text
