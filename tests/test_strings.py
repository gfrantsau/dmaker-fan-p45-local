from __future__ import annotations

import json
from pathlib import Path

TRANSLATIONS_DIR = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "dmaker_fan_p45"
    / "translations"
)


def _load_translation(language: str) -> dict:
    path = TRANSLATIONS_DIR / f"{language}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_config_and_options_translations_are_complete() -> None:
    for language in ("en", "ru"):
        translations = _load_translation(language)

        user_step = translations["config"]["step"]["user"]
        assert set(user_step["data"]) == {"host", "token", "poll_interval"}
        assert set(user_step["data_description"]) == {
            "host",
            "token",
            "poll_interval",
        }

        options_step = translations["options"]["step"]["init"]
        assert options_step["data"]["poll_interval"]
        assert options_step["data_description"]["poll_interval"]
        assert options_step["title"]
        assert options_step["description"]

        assert set(translations["config"]["error"]) == {
            "cannot_connect",
            "invalid_token",
            "wrong_model",
        }
        assert "already_configured" in translations["config"]["abort"]


def test_custom_integration_uses_translation_files() -> None:
    integration_dir = TRANSLATIONS_DIR.parent
    assert (TRANSLATIONS_DIR / "en.json").is_file()
    assert (TRANSLATIONS_DIR / "ru.json").is_file()
    assert not (integration_dir / "strings.json").exists()
