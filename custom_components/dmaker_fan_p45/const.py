DOMAIN = "dmaker_fan_p45"
MODEL = "dmaker.fan.p45"
CONF_TOKEN = "token"
CONF_POLL_INTERVAL = "poll_interval"
DEFAULT_POLL_INTERVAL = 10
MIN_POLL_INTERVAL = 5
MAX_POLL_INTERVAL = 120
SLOW_POLL_INTERVAL_SECONDS = 5.0

PRESET_STRAIGHT = "Straight Wind"
PRESET_NATURAL = "Natural Wind"
PRESET_SLEEP = "Sleep"
PRESET_MODES = {
    PRESET_STRAIGHT: 0,
    PRESET_NATURAL: 1,
    PRESET_SLEEP: 2,
}

FAN_LEVEL_OPTIONS = {
    "Level1": 1,
    "Level2": 2,
    "Level3": 3,
    "Level4": 4,
}

INDICATOR_LIGHT = "indicator_light"
ALARM = "alarm"
CHILD_LOCK = "child_lock"
