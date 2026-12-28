from __future__ import annotations

from typing import ClassVar

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import FAN_LEVEL_OPTIONS
from .entity import P45Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([P45FanLevel(entry.runtime_data)])


class P45FanLevel(P45Entity, SelectEntity):
    """Expose the MIoT fan-level property with its native labels."""

    _attr_name = "Fan Level"
    _attr_options: ClassVar[list[str]] = list(FAN_LEVEL_OPTIONS)

    def __init__(self, coordinator) -> None:
        P45Entity.__init__(self, coordinator, "fan_level")

    @property
    def current_option(self) -> str | None:
        value = self.coordinator.value("fan_level")
        for label, raw_value in FAN_LEVEL_OPTIONS.items():
            if raw_value == value:
                return label
        return None

    async def async_select_option(self, option: str) -> None:
        if option not in FAN_LEVEL_OPTIONS:
            raise ValueError(f"Unsupported fan level: {option}")
        await self.coordinator.async_set_property(
            "fan_level", FAN_LEVEL_OPTIONS[option]
        )
