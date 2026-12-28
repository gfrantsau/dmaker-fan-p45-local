from __future__ import annotations

from typing import ClassVar

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import PRESET_MODES
from .entity import P45Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([P45Fan(entry.runtime_data)])


class P45Fan(P45Entity, FanEntity):
    """P45 fan matching xiaomi-miot's native fan entity behavior."""

    _attr_name = "Fan"
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.PRESET_MODE
        | FanEntityFeature.OSCILLATE
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )
    _attr_preset_modes: ClassVar[list[str]] = list(PRESET_MODES)

    def __init__(self, coordinator) -> None:
        P45Entity.__init__(self, coordinator, "fan")

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.value("power"))

    @property
    def percentage(self) -> int | None:
        value = self.coordinator.value("speed_level")
        if value is None:
            return 0 if not self.is_on else None
        try:
            speed = int(value)
        except (TypeError, ValueError):
            return 0 if not self.is_on else None
        return 0 if not self.is_on else speed

    @property
    def percentage_step(self) -> float:
        return 1

    @property
    def preset_mode(self) -> str | None:
        value = self.coordinator.value("mode")
        for name, raw_value in PRESET_MODES.items():
            if raw_value == value:
                return name
        return None

    @property
    def oscillating(self) -> bool:
        return bool(self.coordinator.value("horizontal_swing"))

    @property
    def extra_state_attributes(self) -> dict[str, int | bool | str | None]:
        power = self.coordinator.value("power")
        mode = self.coordinator.value("mode")
        fan_level = self.coordinator.value("fan_level")
        speed_level = self.coordinator.value("speed_level")
        horizontal_swing = self.coordinator.value("horizontal_swing")
        angle = self.coordinator.value("horizontal_swing_angle")
        return {
            # Native xiaomi-miot-style attribute names.
            "fan.on": power,
            "fan.mode": mode,
            "fan.fan_level": fan_level,
            "fan.horizontal_swing": horizontal_swing,
            "dm_service.speed_level": speed_level,
            "fan.horizontal_swing_included_angle": angle,
            # Existing card compatibility attributes.
            "delay_remain_time": self.coordinator.value("off_delay_time"),
            "fan_level": fan_level,
            "mode_value": mode,
            "horizontal_swing_angle": angle,
            "indicator_light": self.coordinator.value("indicator_light"),
            "alarm": self.coordinator.value("alarm"),
            "physical_controls_locked": self.coordinator.value(
                "physical_controls_locked"
            ),
        }

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs,
    ) -> None:
        value: int | None = None
        if percentage is not None:
            value = max(1, min(100, round(float(percentage))))

        if not self.is_on:
            await self.coordinator.async_set_property("power", True)

        if value is not None:
            await self.coordinator.async_set_property("speed_level", value)

        if preset_mode is not None:
            await self.async_set_preset_mode(preset_mode)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_property("power", False)

    async def async_set_percentage(self, percentage: float) -> None:
        if percentage <= 0:
            await self.async_turn_off()
            return
        await self.async_turn_on(percentage=percentage)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        if preset_mode not in PRESET_MODES:
            raise ValueError(f"Unsupported P45 preset mode: {preset_mode}")
        await self.coordinator.async_set_property(
            "mode", PRESET_MODES[preset_mode]
        )

    async def async_oscillate(self, oscillating: bool) -> None:
        await self.coordinator.async_set_property(
            "horizontal_swing", bool(oscillating)
        )
