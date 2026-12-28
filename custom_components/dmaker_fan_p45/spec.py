from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class MiotPropertySpec:
    key: str
    siid: int
    piid: int
    readable: bool = True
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
    "start_left": MiotPropertySpec("start_left", 8, 3, readable=False),
    "start_right": MiotPropertySpec("start_right", 8, 4, readable=False),
    "natural_list": MiotPropertySpec("natural_list", 8, 5),
    "natural_curve_1": MiotPropertySpec("natural_curve_1", 8, 6),
    "natural_curve_2": MiotPropertySpec("natural_curve_2", 8, 7),
    "natural_curve_3": MiotPropertySpec("natural_curve_3", 8, 8),
    "natural_curve_4": MiotPropertySpec("natural_curve_4", 8, 9),
}

READ_PROPERTIES: Final = tuple(
    spec.key for spec in PROPERTY_SPECS.values() if spec.readable
)
FAST_PROPERTIES: Final = (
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

# Only properties that back real Home Assistant entities are polled. The
# natural_* properties exist in the MIoT spec, but the P45 customization in
# xiaomi-miot excludes them because many devices reject their local reads.
POLL_PROPERTIES: Final = FAST_PROPERTIES

ACTION_SPECS: Final = {
    "toggle": MiotActionSpec("toggle", 2, 1),
    "turn_left": MiotActionSpec("turn_left", 2, 2),
    "turn_right": MiotActionSpec("turn_right", 2, 3),
    "toggle_mode": MiotActionSpec("toggle_mode", 8, 1),
    "loop_gear": MiotActionSpec("loop_gear", 8, 2),
}
