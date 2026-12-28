from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "dmaker_fan_p45_testpkg"
PKG_PATH = ROOT / "custom_components" / "dmaker_fan_p45"

pkg = types.ModuleType(PACKAGE)
pkg.__path__ = [str(PKG_PATH)]
sys.modules.setdefault(PACKAGE, pkg)

fake_miio = types.ModuleType("miio")


class FakeDevice:
    def __init__(self, *args, **kwargs):
        pass


fake_miio.Device = FakeDevice
fake_exceptions = types.ModuleType("miio.exceptions")
fake_exceptions.DeviceException = RuntimeError
sys.modules.setdefault("miio", fake_miio)
sys.modules.setdefault("miio.exceptions", fake_exceptions)

spec_path = importlib.util.spec_from_file_location(
    f"{PACKAGE}.spec", PKG_PATH / "spec.py"
)
spec_module = importlib.util.module_from_spec(spec_path)
sys.modules[spec_path.name] = spec_module
assert spec_path.loader is not None
spec_path.loader.exec_module(spec_module)

miot_path = importlib.util.spec_from_file_location(
    f"{PACKAGE}.miot", PKG_PATH / "miot.py"
)
miot_module = importlib.util.module_from_spec(miot_path)
sys.modules[miot_path.name] = miot_module
assert miot_path.loader is not None
miot_path.loader.exec_module(miot_module)


def test_p45_mapping_covers_all_known_properties() -> None:
    properties = spec_module.PROPERTY_SPECS
    assert len(properties) == 17
    assert properties["power"].siid == 2
    assert properties["speed_level"].siid == 8
    assert properties["off_delay_time"].siid == 3
    assert properties["natural_curve_4"].piid == 9
    assert properties["physical_controls_locked"].siid == 7
    assert properties["start_left"].readable is False
    assert properties["start_right"].readable is False
    assert "child_lock" not in properties


def test_p45_mapping_covers_all_actions() -> None:
    actions = spec_module.ACTION_SPECS
    assert {(a.siid, a.aiid) for a in actions.values()} == {
        (2, 1),
        (2, 2),
        (2, 3),
        (8, 1),
        (8, 2),
    }


def test_result_items_normalizes_result_list_and_single_dict() -> None:
    client = miot_module.P45MiotClient.__new__(miot_module.P45MiotClient)
    assert client._result_items({"result": [{"code": 0, "value": True}]}) == [
        {"code": 0, "value": True}
    ]
    assert client._result_items({"code": 0, "value": 5}) == [
        {"code": 0, "value": 5}
    ]


def test_p45_polling_excludes_unsupported_natural_properties() -> None:
    assert set(spec_module.POLL_PROPERTIES) == {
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
    }
    assert not any(
        name.startswith("natural_") for name in spec_module.POLL_PROPERTIES
    )


def test_action_uses_miot_service_action_did() -> None:
    class RecordingDevice:
        def __init__(self) -> None:
            self.calls = []

        def send(self, command, parameters):
            self.calls.append((command, parameters))
            return {"result": [{"code": 0}]}

    client = miot_module.P45MiotClient.__new__(miot_module.P45MiotClient)
    client.device = RecordingDevice()
    client.action("turn_left")

    assert client.device.calls == [
        (
            "action",
            {
                "did": "call-2-2",
                "siid": 2,
                "aiid": 2,
                "in": [],
            },
        )
    ]
