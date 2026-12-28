from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .coordinator import P45Coordinator

PLATFORMS = [
    Platform.FAN,
    Platform.LIGHT,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.BUTTON,
    Platform.SENSOR,
]

# Entities from earlier versions that are not created by xiaomi-miot for
# dmaker.fan.p45. Remove them from the registry during setup so an upgrade
# does not leave stale entities on the device page.
_OBSOLETE_ENTITY_KEYS = {
    "fan_level",
    "speed_level",
    "natural_list",
    "natural_curve_1",
    "natural_curve_2",
    "natural_curve_3",
    "natural_curve_4",
    "toggle",
    "toggle_mode",
    "loop_gear",
    "child_lock",
    "start_left",
    "start_right",
}

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    return True


def _remove_obsolete_entities(
    hass: HomeAssistant, entry: ConfigEntry
) -> None:
    """Remove entities from older integration layouts."""
    registry = er.async_get(hass)
    unique_prefix = f"{entry.unique_id}_"

    for entity in list(registry.entities.values()):
        if entity.config_entry_id != entry.entry_id:
            continue
        if not entity.unique_id.startswith(unique_prefix):
            continue

        key = entity.unique_id[len(unique_prefix):]
        if key in _OBSOLETE_ENTITY_KEYS or (
            key == "indicator_light" and entity.domain == "switch"
        ):
            registry.async_remove(entity.entity_id)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    _remove_obsolete_entities(hass, entry)
    coordinator = P45Coordinator(hass, entry)
    entry.runtime_data = coordinator
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
