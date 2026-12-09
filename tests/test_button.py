import sys
import types
import asyncio
from pathlib import Path


def _setup_modules(monkeypatch, last_state=None):
    package = types.ModuleType("consumable_expiration")
    package.__path__ = [
        str(
            Path(__file__).resolve().parents[1]
            / "custom_components"
            / "consumable_expiration"
        )
    ]
    monkeypatch.setitem(sys.modules, "consumable_expiration", package)
    sys.modules.pop("consumable_expiration.button", None)
    sys.modules.pop("consumable_expiration.util", None)

    ha_module = types.ModuleType("homeassistant")
    components = types.ModuleType("homeassistant.components")
    button_module = types.ModuleType("homeassistant.components.button")

    class ButtonEntity:
        def __init__(self):
            self._attr_state = None
        @property
        def state(self):
            return self._attr_state
        def async_write_ha_state(self):
            pass
        async def async_added_to_hass(self):
            pass
    button_module.ButtonEntity = ButtonEntity
    components.button = button_module
    ha_module.components = components

    config_entries = types.ModuleType("homeassistant.config_entries")
    class ConfigEntry:
        def __init__(self):
            self.entry_id = "1"
            self.data = {}
            self.options = {}
    config_entries.ConfigEntry = ConfigEntry

    core = types.ModuleType("homeassistant.core")
    class HomeAssistant:
        def __init__(self):
            self.config_entries = types.SimpleNamespace(async_update_entry=lambda *args, **kwargs: None)
    core.HomeAssistant = HomeAssistant

    helpers = types.ModuleType("homeassistant.helpers")
    entity = types.ModuleType("homeassistant.helpers.entity")
    class DeviceInfo:
        def __init__(self, **kwargs):
            pass
    entity.DeviceInfo = DeviceInfo
    entity_platform = types.ModuleType("homeassistant.helpers.entity_platform")
    entity_platform.AddEntitiesCallback = object
    restore_state = types.ModuleType("homeassistant.helpers.restore_state")
    class RestoreEntity:
        async def async_get_last_state(self):
            return last_state
    restore_state.RestoreEntity = RestoreEntity
    helpers.entity = entity
    helpers.entity_platform = entity_platform
    helpers.restore_state = restore_state

    monkeypatch.setitem(sys.modules, "homeassistant", ha_module)
    monkeypatch.setitem(sys.modules, "homeassistant.components", components)
    monkeypatch.setitem(sys.modules, "homeassistant.components.button", button_module)
    monkeypatch.setitem(sys.modules, "homeassistant.config_entries", config_entries)
    monkeypatch.setitem(sys.modules, "homeassistant.core", core)
    monkeypatch.setitem(sys.modules, "homeassistant.helpers", helpers)
    monkeypatch.setitem(sys.modules, "homeassistant.helpers.entity", entity)
    monkeypatch.setitem(sys.modules, "homeassistant.helpers.entity_platform", entity_platform)
    monkeypatch.setitem(sys.modules, "homeassistant.helpers.restore_state", restore_state)

    return core, config_entries


def test_button_default_state(monkeypatch):
    core, config_entries = _setup_modules(monkeypatch)
    from consumable_expiration.button import MarkReplacedButton, CONF_NAME

    hass = core.HomeAssistant()
    entry = config_entries.ConfigEntry()
    entry.data = {CONF_NAME: "Test"}

    button = MarkReplacedButton(hass, entry)
    assert button.state == "idle"


def test_button_resets_state_on_add(monkeypatch):
    core, config_entries = _setup_modules(monkeypatch)
    from consumable_expiration.button import MarkReplacedButton, CONF_NAME

    hass = core.HomeAssistant()
    entry = config_entries.ConfigEntry()
    entry.data = {CONF_NAME: "Test"}

    button = MarkReplacedButton(hass, entry)
    button._attr_state = "changed"

    asyncio.run(button.async_added_to_hass())

    assert button.state == "idle"


def test_button_does_not_restore_last_state(monkeypatch):
    last = types.SimpleNamespace(state="2024-01-01T00:00:00")
    core, config_entries = _setup_modules(monkeypatch, last_state=last)
    from consumable_expiration.button import MarkReplacedButton, CONF_NAME

    hass = core.HomeAssistant()
    entry = config_entries.ConfigEntry()
    entry.data = {CONF_NAME: "Test"}

    button = MarkReplacedButton(hass, entry)
    asyncio.run(button.async_added_to_hass())

    assert button.state == "idle"


def test_button_replacement_clears_override_and_preserves_schedule(monkeypatch):
    core, config_entries = _setup_modules(monkeypatch)
    from consumable_expiration.button import MarkReplacedButton
    from consumable_expiration.const import (
        CONF_START_DATE, CONF_EXPIRY_DATE_OVERRIDE, CONF_SCHEDULE,
        CONF_MONTH_DAY, SCHEDULE_MONTH_DAY,
    )
    import datetime as dt

    hass = core.HomeAssistant()
    entry = config_entries.ConfigEntry()
    entry.options = {
        CONF_START_DATE: "2024-01-01", CONF_EXPIRY_DATE_OVERRIDE: "2024-02-02",
        CONF_SCHEDULE: SCHEDULE_MONTH_DAY, CONF_MONTH_DAY: 1,
    }
    hass.config_entries.async_update_entry = lambda entry, options: setattr(entry, "options", options)
    asyncio.run(MarkReplacedButton(hass, entry).async_press())
    assert entry.options[CONF_START_DATE] == dt.date.today().isoformat()
    assert entry.options[CONF_EXPIRY_DATE_OVERRIDE] is None
    assert entry.options[CONF_SCHEDULE] == SCHEDULE_MONTH_DAY
    assert entry.options[CONF_MONTH_DAY] == 1
