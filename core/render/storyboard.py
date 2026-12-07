"""Input contract for the five-act Density preset."""

from bisect import bisect_right
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re

FORMAT = {"width": 1280, "height": 720, "fps": 30}


# The score and choreography are authored on this 128-beat reference grid.
REFERENCE = (0, 15, 30, 81, 102, 128)


class Timeline:
    def __init__(self, duration=60, bpm=128):
        self.duration = self._positive("duration_sec", duration)
        self.bpm = self._positive("bpm", bpm)
        self.beat_sec = 60 / self.bpm
        total = self.duration / self.beat_sec
        proportional = tuple(total * beat / 128 for beat in REFERENCE)
        snapped = (0, *(math.floor(x + 0.5) for x in proportional[1:-1]), total)
        self.beats = snapped if all(b > a for a, b in zip(snapped, snapped[1:])) else proportional
        self.frames = round(self.duration * FORMAT["fps"])
        self.frame_edges = tuple(math.ceil(b * self.beat_sec * FORMAT["fps"] - 1e-9)
                                 for b in self.beats[:-1]) + (self.frames,)
        if any(b <= a for a, b in zip(self.frame_edges, self.frame_edges[1:])) or self.frames - self.frame_edges[-2] < 3:
            raise ValueError("duration_sec is too short to show five acts and the settled capsule at 30 fps.")

    @staticmethod
    def _positive(field, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{field} must be a finite positive number.")
        return float(value)

    @staticmethod
    def _map(value, source, target):
        if source == target:
            return value
        i = min(len(source) - 2, max(0, bisect_right(source, value) - 1))
        fraction = (value - source[i]) / (source[i + 1] - source[i])
        return target[i] + fraction * (target[i + 1] - target[i])

    def cue(self, reference):
        """Translate an authored motion or score cue into actual musical beats."""
        return self._map(reference, REFERENCE, self.beats)

    def reference(self, beat):
        return self._map(beat, self.beats, REFERENCE)


def check_format(config):
    for field, expected in FORMAT.items():
        value = config.get(field, expected)
        if value != expected:
            raise ValueError(f"{field}={value!r} is unsupported. This preset requires {field}={expected}.")

    return Timeline(config.get("duration_sec", 60), config.get("bpm", 128))


@dataclass(frozen=True)
class MediaEntry:
    key: str
    format: str
    start_sec: float = 0.0
    end_sec: float | None = None

    @property
    def filename(self):
        return f"{self.key}.{self.format}"


def _media_second(item, label, field, default):
    if field not in item:
        return default
    value = item[field]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{label}.{field} must be a finite non-negative number.")
    return float(value)


def media_entries(items):
    if not isinstance(items, list) or not items:
        raise ValueError("media must be a non-empty array of JPEG or MP4 entries.")
    entries = []
    keys = set()
    for index, item in enumerate(items):
        label = f"media[{index}]"
        key = item.get("key") if isinstance(item, dict) else None
        if not isinstance(key, str) or not re.fullmatch(r"[\w-][\w.-]*", key):
            raise ValueError(f"{label}.key must be a safe filename stem: {key!r}")
        if re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³]", key.split(".")[0], re.IGNORECASE):
            raise ValueError(f"{label}.key uses a reserved filename: {key!r}")
        if key.casefold() in keys:
            raise ValueError("media keys must be unique (case-insensitive).")
        keys.add(key.casefold())

        local = item.get("local_file", "")
        if "local_file" in item and (not isinstance(local, str) or not local):
            raise ValueError(f"{label}.local_file must be a non-empty path.")
        inferred = "mp4" if Path(local).suffix.lower() == ".mp4" else "jpg"
        kind = item.get("format", inferred)
        if kind not in ("jpg", "mp4"):
            raise ValueError(f"{label}.format must be jpg or mp4.")
        if kind == "jpg" and ("start_sec" in item or "end_sec" in item):
            raise ValueError(f"{label}.start_sec and end_sec require MP4 format.")
        if kind == "mp4" and "source_second" in item:
            raise ValueError(f"{label}.source_second is for extracting a JPEG. Use start_sec to trim an MP4.")
        start = _media_second(item, label, "start_sec", 0.0)
        end = _media_second(item, label, "end_sec", None)
        if end is not None and end <= start:
            raise ValueError(f"{label}.end_sec must be greater than start_sec.")
        entries.append(MediaEntry(key, kind, start, end))
    return entries


def load_config(path):
    config = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(config, dict):
        raise ValueError("The storyboard must be a JSON object.")
    return config


def _check_text(item, required, *, optional=(), prefix=""):
    for field in required:
        if not isinstance(item.get(field), str):
            raise ValueError(f"{prefix}{field} must be a string.")
    for field in optional:
        if field in item and not isinstance(item[field], str):
            raise ValueError(f"{prefix}{field} must be a string.")


def _check_index(value, field, size, *, optional=False):
    if optional and value is None:
        return
    if type(value) is not int or not 0 <= value < size:
        raise ValueError(f"{field} must be an integer from 0 to {size - 1}.")


def _object_list(config, field):
    items = config.get(field)
    if not isinstance(items, list) or not items:
        raise ValueError(f"{field} must be a non-empty array.")
    for index, item in enumerate(items):
        label = f"{field}[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{label} must be an object.")
        yield label, item


def validate_storyboard(config):
    """Validate the fields the renderer consumes before opening media or encoding."""
    timeline = check_format(config)
    media = media_entries(config.get("media"))
    _check_text(config, ("opening_word", "opening_sub", "opening_tag"))

    if "accent_rgb" in config:
        accent = config["accent_rgb"]
        if not isinstance(accent, list) or len(accent) != 3 or any(
            type(channel) is not int or not 0 <= channel <= 255 for channel in accent
        ):
            raise ValueError("accent_rgb must contain three integers from 0 to 255.")
    if "climax_stamps" in config:
        stamps = config["climax_stamps"]
        if not isinstance(stamps, list) or not stamps or any(not isinstance(text, str) for text in stamps):
            raise ValueError("climax_stamps must be a non-empty array of strings.")

    for label, slam in _object_list(config, "slams"):
        _check_text(slam, ("text",), optional=("sub",), prefix=f"{label}.")
        if "dark" in slam and not isinstance(slam["dark"], bool):
            raise ValueError(f"{label}.dark must be a boolean.")
        _check_index(slam.get("flash_media_index"), f"{label}.flash_media_index", len(media), optional=True)

    for label, chapter in _object_list(config, "chapters"):
        _check_text(chapter, ("title_en", "title_zh", "path"), optional=("telemetry", "badge"), prefix=f"{label}.")
        _check_index(chapter.get("media_index"), f"{label}.media_index", len(media))

    outro = config.get("outro")
    if not isinstance(outro, dict):
        raise ValueError("outro must be an object.")
    _check_text(outro, ("headline", "brand", "path"), prefix="outro.")
    _check_index(outro.get("media_index"), "outro.media_index", len(media), optional=True)
    return timeline, media
