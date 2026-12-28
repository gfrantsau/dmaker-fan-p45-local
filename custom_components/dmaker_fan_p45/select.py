from __future__ import annotations

from typing import ClassVar

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import P45Entity


ANGLE_OPTIONS: ClassVar[dict[str, int]] = {
    "30": 30,
    "60": 60,
    "90": 90,
    "120": 120,
    "150": 150,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([P45SwingAngle(entry.runtime_data)])


class P45SwingAngle(P45Entity, SelectEntity):
    """Expose the MIoT horizontal swing included angle."""

    _attr_name = "Horizontal Swing Included Angle"
    _attr_options: ClassVar[list[str]] = list(ANGLE_OPTIONS)

    def __init__(self, coordinator) -> None:
        P45Entity.__init__(self, coordinator, "horizontal_swing_angle")

    @property
    def current_option(self) -> str | None:
        value = self.coordinator.value("horizontal_swing_angle")
        try:
            value = int(value)
        except (TypeError, ValueError):
            return None
        for label, raw_value in ANGLE_OPTIONS.items():
            if raw_value == value:
                return label
        return None

    async def async_select_option(self, option: str) -> None:
        if option not in ANGLE_OPTIONS:
            raise ValueError(f"Unsupported P45 swing angle: {option}")
        await self.coordinator.async_set_property(
            "horizontal_swing_angle", ANGLE_OPTIONS[option]
        )
