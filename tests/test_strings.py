from __future__ import annotations

import json
from pathlib import Path


STRINGS_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "dmaker_fan_p45"
    / "strings.json"
)


def _load_strings() -> dict:
    return json.loads(STRINGS_PATH.read_text(encoding="utf-8"))


def test_config_flow_strings_are_complete() -> None:
    strings = _load_strings()

    user_step = strings["config"]["step"]["user"]
    assert user_step["data"]["poll_interval"] == (
        "Status polling interval (seconds)"
    )
    assert set(user_step["data"]) == {"host", "token", "poll_interval"}
    assert set(user_step["data_description"]) == {
        "host",
        "token",
        "poll_interval",
    }

    options_step = strings["options"]["step"]["init"]
    assert options_step["title"] == "Status polling"
    assert options_step["data"]["poll_interval"] == (
        "Status polling interval (seconds)"
    )
    assert "poll_interval" in options_step["data_description"]


def test_config_flow_errors_are_translated() -> None:
    errors = _load_strings()["config"]["error"]
    assert set(errors) == {"cannot_connect", "invalid_token", "wrong_model"}
