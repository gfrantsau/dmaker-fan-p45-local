from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import P45Entity


@dataclass(frozen=True, kw_only=True)
class P45SwitchDescription(SwitchEntityDescription):
    """Describe a P45 switch entity."""


DESCRIPTIONS = [
    P45SwitchDescription(
        key="alarm",
        name="Alarm",
        entity_category=EntityCategory.CONFIG,
    ),
    P45SwitchDescription(
        key="horizontal_swing",
        name="Horizontal Swing",
    ),
    P45SwitchDescription(
        key="physical_controls_locked",
        name="Physical Control Locked",
        entity_category=EntityCategory.CONFIG,
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up P45 switch entities."""
    async_add_entities(
        [
            P45Switch(entry.runtime_data, description)
            for description in DESCRIPTIONS
        ]
    )


class P45Switch(P45Entity, SwitchEntity):
    """Represent a P45 switch property."""

    entity_description: P45SwitchDescription

    def __init__(
        self, coordinator, description: P45SwitchDescription
    ) -> None:
        P45Entity.__init__(self, coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        """Return the current switch state."""
        value = self.coordinator.value(self.entity_description.key)
        return bool(value) if value is not None else False

    async def async_turn_on(self, **kwargs) -> None:
        """Turn the switch on."""
        await self.coordinator.async_set_property(
            self.entity_description.key, True
        )

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the switch off."""
        await self.coordinator.async_set_property(
            self.entity_description.key, False
        )
