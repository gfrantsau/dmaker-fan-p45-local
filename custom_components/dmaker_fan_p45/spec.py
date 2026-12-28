from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class MiotPropertySpec:
    key: str
    siid: int
    piid: int
    writable: bool = True

    @property
    def did(self) -> str:
        return f"{self.siid}-{self.piid}"


@dataclass(frozen=True, slots=True)
class MiotActionSpec:
    key: str
    siid: int
    aiid: int


PROPERTY_SPECS: Final = {
    "power": MiotPropertySpec("power", 2, 1),
    "fan_level": MiotPropertySpec("fan_level", 2, 2),
    "mode": MiotPropertySpec("mode", 2, 3),
    "horizontal_swing": MiotPropertySpec("horizontal_swing", 2, 4),
    "horizontal_swing_angle": MiotPropertySpec("horizontal_swing_angle", 2, 5),
    "indicator_light": MiotPropertySpec("indicator_light", 4, 1),
    "alarm": MiotPropertySpec("alarm", 5, 1),
    "physical_controls_locked": MiotPropertySpec("physical_controls_locked", 7, 1),
    "off_delay_time": MiotPropertySpec("off_delay_time", 3, 1),
    "speed_level": MiotPropertySpec("speed_level", 8, 1),
}

POLL_PROPERTIES: Final = (
    "power",
    "fan_level",
    "mode",
    "horizontal_swing",
    "horizontal_swing_angle",
    "indicator_light",
    "alarm",
    "physical_controls_locked",
    "off_delay_time",
    "speed_level",
)

ACTION_SPECS: Final = {
    "turn_left": MiotActionSpec("turn_left", 2, 2),
    "turn_right": MiotActionSpec("turn_right", 2, 3),
}
