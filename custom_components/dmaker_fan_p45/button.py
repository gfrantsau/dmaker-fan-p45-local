from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import P45Entity


@dataclass(frozen=True, kw_only=True)
class P45ButtonDescription:
    key: str
    name: str
    enabled_by_default: bool = True


DESCRIPTIONS = [
    P45ButtonDescription(key="turn_left", name="Turn Left"),
    P45ButtonDescription(key="turn_right", name="Turn Right"),
    P45ButtonDescription(
        key="toggle_mode", name="Toggle Mode", enabled_by_default=False
    ),
    P45ButtonDescription(
        key="loop_gear", name="Loop Gear", enabled_by_default=False
    ),
    P45ButtonDescription(
        key="toggle", name="Toggle Power", enabled_by_default=False
    ),
    P45ButtonDescription(
        key="start_left", name="Start Left", enabled_by_default=False
    ),
    P45ButtonDescription(
        key="start_right", name="Start Right", enabled_by_default=False
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities(
        [
            P45Button(entry.runtime_data, description)
            for description in DESCRIPTIONS
        ]
    )


class P45Button(P45Entity, ButtonEntity):
    entity_description: P45ButtonDescription

    def __init__(
        self, coordinator, description: P45ButtonDescription
    ) -> None:
        P45Entity.__init__(self, coordinator, description.key)
        self.entity_description = description
        self._attr_entity_registry_enabled_default = (
            description.enabled_by_default
        )

    async def async_press(self) -> None:
        if self.entity_description.key in {"start_left", "start_right"}:
            await self.coordinator.async_write_only_property(
                self.entity_description.key, True
            )
            return
        await self.coordinator.async_action(self.entity_description.key)
