from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import P45Entity


@dataclass(frozen=True, kw_only=True)
class P45ButtonDescription(ButtonEntityDescription):
    """Describe a P45 action button."""


DESCRIPTIONS = [
    P45ButtonDescription(key="turn_left", name="Turn Left"),
    P45ButtonDescription(key="turn_right", name="Turn Right"),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up P45 action buttons."""
    async_add_entities(
        [
            P45Button(entry.runtime_data, description)
            for description in DESCRIPTIONS
        ]
    )


class P45Button(P45Entity, ButtonEntity):
    """Represent a P45 action button."""

    entity_description: P45ButtonDescription

    def __init__(
        self, coordinator, description: P45ButtonDescription
    ) -> None:
        P45Entity.__init__(self, coordinator, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        """Press the MIoT action button."""
        await self.coordinator.async_action(self.entity_description.key)
