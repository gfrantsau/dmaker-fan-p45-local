from __future__ import annotations

from typing import ClassVar

from homeassistant.components.light import ColorMode, LightEntity
from homeassistant.const import EntityCategory
from homeassistant.helpers.restore_state import RestoreEntity

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import P45Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([P45IndicatorLight(entry.runtime_data)])


class P45IndicatorLight(P45Entity, LightEntity, RestoreEntity):
    """Indicator light matching xiaomi-miot's config light entity."""

    _attr_name = "Indicator Light"
    _attr_supported_color_modes: ClassVar[set[ColorMode]] = {ColorMode.ONOFF}
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        P45Entity.__init__(self, coordinator, "indicator_light")

    @property
    def is_on(self) -> bool:
        value = self.coordinator.value("indicator_light")
        return bool(value) if value is not None else False

    @property
    def color_mode(self) -> ColorMode:
        return ColorMode.ONOFF

    def _restore_state(self) -> bool | None:
        state = self.coordinator.value("indicator_light")
        return bool(state) if state is not None else None

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_property("indicator_light", True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_property("indicator_light", False)
