"""Input contract for the five-act Density preset."""

from bisect import bisect_right
import math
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
