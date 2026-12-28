from __future__ import annotations

from typing import ClassVar

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .entity import P45Entity


class P45SwingAngle(P45Entity, SelectEntity, RestoreEntity):
    """Swing-angle select matching xiaomi-miot's property select."""

    _attr_name = "Horizontal Swing Included Angle"
    _attr_options: ClassVar[list[str]] = ["30", "60", "90", "120", "150"]

    def __init__(self, coordinator) -> None:
        P45Entity.__init__(self, coordinator, "horizontal_swing_angle")

    @property
    def current_option(self) -> str | None:
        value = self.coordinator.value("horizontal_swing_angle")
        try:
            value = int(value)
        except (TypeError, ValueError):
            return None
        return str(value) if str(value) in self._attr_options else None

    async def async_select_option(self, option: str) -> None:
        if option not in self._attr_options:
            raise ValueError(f"Unsupported P45 swing angle: {option}")
        await self.coordinator.async_set_property(
            "horizontal_swing_angle", int(option)
        )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([P45SwingAngle(entry.runtime_data)])
