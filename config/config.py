from pathlib import Path
import json

DEFAULTS_PATH = Path("config/defaults.json")
CONFIG_PATH = Path("config/config.json")

with open(DEFAULTS_PATH, "r") as f:
    config = json.load(f)

if CONFIG_PATH.exists():
    with open(CONFIG_PATH, "r") as f:
        user_config = json.load(f)

    for key, value in user_config.items():
        if isinstance(value, dict) and isinstance(config.get(key), dict):
            config[key].update(value)
        else:
            config[key] = value