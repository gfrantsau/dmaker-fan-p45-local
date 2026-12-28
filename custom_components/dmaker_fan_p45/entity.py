from __future__ import annotations

from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import P45Coordinator


class P45Entity(CoordinatorEntity[P45Coordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: P45Coordinator, key: str) -> None:
        super().__init__(coordinator)
        self._p45_key = key
        self._attr_unique_id = f"{coordinator.unique_id}_{key}"

    @property
    def device_info(self) -> dict:
        return self.coordinator.device_info
