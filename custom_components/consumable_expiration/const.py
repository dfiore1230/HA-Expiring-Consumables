
from __future__ import annotations

DOMAIN = "consumable_expiration"

CONF_NAME = "name"
CONF_ITEM_TYPE = "item_type"
CONF_DURATION_DAYS = "duration_days"
CONF_START_DATE = "start_date"
CONF_EXPIRY_DATE_OVERRIDE = "expiry_date_override"
CONF_ICON = "icon"
CONF_SCHEDULE = "schedule"
CONF_MONTH_DAY = "month_day"
CONF_WEEKDAY = "weekday"
CONF_WEEK_ORDINAL = "week_ordinal"

SCHEDULE_INTERVAL = "interval"
SCHEDULE_MONTH_DAY = "monthly_day"
SCHEDULE_MONTH_WEEKDAY = "monthly_weekday"

# Default icon mapping for common items (Material Design Icons names)
DEFAULT_ICON_MAP = {
    "water filter": "mdi:water-outline",
    "ac filter": "mdi:hvac",
    "vacuum brush": "mdi:robot-vacuum",
    "fan filter": "mdi:fan",
    "uv light": "mdi:weather-sunny-alert",
    "air purifier filter": "mdi:air-purifier",
    "furnace filter": "mdi:air-filter",
    "humidifier filter": "mdi:air-humidifier",
    "dehumidifier filter": "mdi:air-humidifier-off",
    "refrigerator filter": "mdi:fridge-outline",
    "coffee machine filter": "mdi:coffee-maker",
    "range hood filter": "mdi:air-filter",
    "dryer filter": "mdi:tumble-dryer",
    "vacuum filter": "mdi:robot-vacuum",
    "vacuum bag": "mdi:vacuum",
    "vacuum mop pad": "mdi:robot-vacuum",
    "pool filter": "mdi:pool",
    "aquarium filter": "mdi:fishbowl-outline",
    "water softener salt": "mdi:water",
    "toothbrush head": "mdi:toothbrush-electric",
    "razor blade": "mdi:razor-double-edge",
    "contact lenses": "mdi:eye-outline",
    "sponge": "mdi:spray-bottle",
    "cleaning cloth": "mdi:spray-bottle",
    "dishwasher cleaner": "mdi:dishwasher",
    "washing machine cleaner": "mdi:washing-machine",
    "descaler": "mdi:kettle-outline",
    "smoke detector battery": "mdi:smoke-detector",
    "carbon monoxide detector": "mdi:molecule-co",
    "battery": "mdi:battery",
    "light bulb": "mdi:lightbulb-outline",
    "printer ink": "mdi:printer",
    "printer toner": "mdi:printer",
    "fire extinguisher": "mdi:fire-extinguisher",
    "first aid supplies": "mdi:medical-bag",
    "pet food": "mdi:paw",
    "cat litter": "mdi:cat",
    "plant fertilizer": "mdi:flower",
}
