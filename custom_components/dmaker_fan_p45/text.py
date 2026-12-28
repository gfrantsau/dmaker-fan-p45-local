from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.text import TextEntity, TextEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import P45Entity


@dataclass(frozen=True, kw_only=True)
class P45TextDescription(TextEntityDescription):
    key: str
    name: str


DESCRIPTIONS = [
    P45TextDescription(
        key="natural_list",
        name="Natural wind list",
        entity_category=EntityCategory.CONFIG,
    ),
    P45TextDescription(
        key="natural_curve_1",
        name="Natural wind curve 1",
        entity_category=EntityCategory.CONFIG,
    ),
    P45TextDescription(
        key="natural_curve_2",
        name="Natural wind curve 2",
        entity_category=EntityCategory.CONFIG,
    ),
    P45TextDescription(
        key="natural_curve_3",
        name="Natural wind curve 3",
        entity_category=EntityCategory.CONFIG,
    ),
    P45TextDescription(
        key="natural_curve_4",
        name="Natural wind curve 4",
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
            P45Text(entry.runtime_data, description)
            for description in DESCRIPTIONS
        ]
    )


class P45Text(P45Entity, TextEntity):
    entity_description: P45TextDescription

    def __init__(
        self, coordinator, description: P45TextDescription
    ) -> None:
        P45Entity.__init__(self, coordinator, description.key)
        self.entity_description = description
        self._attr_entity_category = EntityCategory.CONFIG

    @property
    def native_value(self) -> str | None:
        value = self.coordinator.value(self.entity_description.key)
        return None if value is None else str(value)

    async def async_set_value(self, value: str) -> None:
        await self.coordinator.async_set_property(
            self.entity_description.key, value
        )
