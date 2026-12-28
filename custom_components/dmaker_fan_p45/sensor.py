from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import P45Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities(
        [P45TimerRemaining(entry.runtime_data)], update_before_add=True
    )


class P45TimerRemaining(P45Entity, SensorEntity):
    """Show the real device-side remaining power-off countdown."""

    _attr_name = "Off Timer Remaining"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_state_class = "measurement"

    def __init__(self, coordinator) -> None:
        P45Entity.__init__(self, coordinator, "off_timer_remaining")

    @property
    def native_value(self) -> float | None:
        value = self.coordinator.value("off_delay_time")
        try:
            return float(value) if value is not None else None
        except (TypeError, ValueError):
            return None
