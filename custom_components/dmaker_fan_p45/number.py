from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.number import (
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreNumber

from .entity import P45Entity


@dataclass(frozen=True, kw_only=True)
class P45NumberDescription(NumberEntityDescription):
    min_value: float
    max_value: float
    step_value: float


DESCRIPTIONS = [
    P45NumberDescription(
        key="off_delay_time",
        name="Power Off Delay Time",
        native_min_value=0,
        native_max_value=480,
        native_step=1,
        native_unit_of_measurement="min",
        min_value=0,
        max_value=480,
        step_value=1,
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities(
        [P45Number(entry.runtime_data, description) for description in DESCRIPTIONS]
    )


class P45Number(P45Entity, NumberEntity, RestoreNumber):
    entity_description: P45NumberDescription
    _attr_mode = NumberMode.AUTO

    def __init__(
        self, coordinator, description: P45NumberDescription
    ) -> None:
        P45Entity.__init__(self, coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float | None:
        value = self.coordinator.value(self.entity_description.key)
        try:
            return float(value) if value is not None else None
        except (TypeError, ValueError):
            return None

    async def async_set_native_value(self, value: float) -> None:
        description = self.entity_description
        value = max(
            description.min_value, min(description.max_value, float(value))
        )
        if not value.is_integer():
            raise ValueError("Power Off Delay Time must be an integer")
        await self.coordinator.async_set_property(description.key, int(value))
