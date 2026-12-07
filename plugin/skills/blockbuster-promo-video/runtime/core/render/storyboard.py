"""Input contract for the five-act Density preset."""

import re

FORMAT = {"bpm": 128, "duration_sec": 60, "width": 1280, "height": 720, "fps": 30}


def check_format(config):
    for field, expected in FORMAT.items():
        value = config.get(field, expected)
        if value != expected:
            raise ValueError(f"{field}={value!r} is unsupported. This preset requires {field}={expected}.")


def media_keys(items):
    if not isinstance(items, list) or not items:
        raise ValueError("The storyboard needs at least one JPEG.")
    keys = []
    for item in items:
        key = item.get("key") if isinstance(item, dict) else None
        if not isinstance(key, str) or not re.fullmatch(r"[\w-][\w.-]*", key):
            raise ValueError(f"Invalid media filename key: {key!r}")
        if re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³]", key.split(".")[0], re.IGNORECASE):
            raise ValueError(f"Reserved media filename: {key!r}")
        keys.append(key)
    if len(set(key.casefold() for key in keys)) != len(keys):
        raise ValueError("Media keys must be unique.")
    return keys
