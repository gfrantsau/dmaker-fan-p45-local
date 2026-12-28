from __future__ import annotations

from typing import ClassVar

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import FAN_LEVEL_OPTIONS, PRESET_MODES
from .entity import P45Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([P45Fan(entry.runtime_data)])


class P45Fan(P45Entity, FanEntity):
    """Main fan entity using the native P45 1-100 speed property."""

    _attr_name = "Fan"
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.PRESET_MODE
        | FanEntityFeature.OSCILLATE
    )
    _attr_preset_modes: ClassVar[list[str]] = list(PRESET_MODES)
    _attr_speed_list: ClassVar[list[str]] = list(FAN_LEVEL_OPTIONS)

    def __init__(self, coordinator) -> None:
        P45Entity.__init__(self, coordinator, "fan")

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.value("power"))

    @property
    def percentage(self) -> int | None:
        if not self.is_on:
            return 0
        value = self.coordinator.value("speed_level")
        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return None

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
        """Expose native P45 state and maker-specific values like Xiaomi Miot."""
        return {
            "delay_remain_time": self.coordinator.value("off_delay_time"),
            "fan_level": self.coordinator.value("fan_level"),
            "mode_value": self.coordinator.value("mode"),
            "horizontal_swing_angle": self.coordinator.value(
                "horizontal_swing_angle"
            ),
            "indicator_light": self.coordinator.value("indicator_light"),
            "alarm": self.coordinator.value("alarm"),
            "physical_controls_locked": self.coordinator.value("child_lock"),
            "natural_list": self.coordinator.value("natural_list"),
            "natural_e": self.coordinator.value("natural_curve_1"),
            "natural_f": self.coordinator.value("natural_curve_2"),
            "natural_g": self.coordinator.value("natural_curve_3"),
            "natural_h": self.coordinator.value("natural_curve_4"),
        }

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs,
    ) -> None:
        if percentage == 0:
            await self.async_turn_off()
            return
        await self.coordinator.async_set_property("power", True)
        if percentage is not None:
            await self.async_set_percentage(percentage)
        if preset_mode is not None:
            await self.async_set_preset_mode(preset_mode)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_property("power", False)

    async def async_set_percentage(self, percentage: float) -> None:
        value = round(float(percentage))
        if value <= 0:
            await self.async_turn_off()
            return
        value = min(100, value)
        if not self.is_on:
            await self.coordinator.async_set_property("power", True)
        await self.coordinator.async_set_property("speed_level", value)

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
