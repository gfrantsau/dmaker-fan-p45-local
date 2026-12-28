from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.core import HomeAssistant

from .entity import P45Entity


@dataclass(frozen=True, kw_only=True)
class P45SwitchDescription:
    key: str
    name: str
    entity_category: EntityCategory | None = None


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
    async_add_entities(
        [
            P45Switch(entry.runtime_data, description)
            for description in DESCRIPTIONS
        ]
    )


class P45Switch(P45Entity, SwitchEntity, RestoreEntity):
    entity_description: P45SwitchDescription

    def __init__(
        self, coordinator, description: P45SwitchDescription
    ) -> None:
        P45Entity.__init__(self, coordinator, description.key)
        self.entity_description = description
        if description.entity_category is not None:
            self._attr_entity_category = description.entity_category

    @property
    def is_on(self) -> bool:
        value = self.coordinator.value(self.entity_description.key)
        return bool(value) if value is not None else False

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_property(
            self.entity_description.key, True
        )

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_property(
            self.entity_description.key, False
        )
