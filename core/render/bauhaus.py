"""Validate a Bauhaus storyboard and compile its shots to whole frames."""

import base64
from io import BytesIO
import json
import math
from pathlib import Path


STYLE = "bauhaus-3d-reel"
TEMPLATE = Path(__file__).resolve().parents[2] / "styles" / STYLE / "templates"
SCENES = {"type": 1.8, "form": 3.6, "grid": 3.8, "flow": 2.1, "light": 1.6, "end": 2.1}
ACTION_CUES = {
    "type": (0.45, 0.92, 1.35),
    "form": (0.45, 1.25, 2.00, 2.75, 3.2),
    "grid": (0.35, 1.25, 2.10, 3.25),
    "flow": (0.55, 0.90, 1.30, 1.85),
    "light": (0.20, 0.70, 0.80, 1.40),
    "end": (0.18, 0.55),
}
THEMES = {"bauhaus_classic", "industrial_red", "cobalt_tech"}


def _snap_edges(edges, step, minimum=1):
    """Snap interior edges to the supplied frame grid where each interval can fit."""
    result = [edges[0]]
    for index, edge in enumerate(edges[1:-1], 1):
        low = result[-1] + minimum
        high = max(low, min(edges[index + 1] - minimum, edges[-1] - (len(edges) - 1 - index) * minimum))
        snapped = round(round(edge / step) * step)
        result.append(snapped if low <= snapped <= high else max(low, min(edge, high)))
    return [*result, edges[-1]]


def _shot_timing(source, fps, bpm, rhythm):
    custom = "shots" in source
    if custom:
        shots = source["shots"]
        if not isinstance(shots, list) or not 1 <= len(shots) <= 40:
            raise ValueError("shots must be a nonempty array of up to 40 shots.")
    else:
        duration = source.get("duration_sec", 15)
        if type(duration) not in (int, float) or not 10 <= duration <= 20:
            raise ValueError("duration_sec must be a number from 10 to 20.")
        shots = [{"scene": scene, "duration_sec": span * duration / 15} for scene, span in SCENES.items()]

    scenes, edges, elapsed = [], [0], 0
    beat_sec = 60 / bpm
    for index, shot in enumerate(shots):
        if not isinstance(shot, dict) or not isinstance(shot.get("scene"), str) or shot["scene"] not in SCENES:
            raise ValueError(f"shots[{index}].scene must be one of {', '.join(SCENES)}.")
        scene = shot["scene"]
        if "beats" in shot:
            count = shot["beats"]
            if "duration_sec" in shot or type(count) not in (int, float) or not 1 <= count <= 52 or count * 2 % 1:
                raise ValueError(f"shots[{index}].beats takes whole or half beats from 1 to 52, in place of duration_sec.")
            span = count * beat_sec
        else:
            span = shot.get("duration_sec")
            if type(span) not in (int, float) or not 0.5 <= span <= 20:
                raise ValueError(f"shots[{index}].duration_sec must be a number from 0.5 to 20.")
        elapsed += span
        edges.append(round(elapsed * fps))
        scenes.append(scene)
    if not 10 - 1e-6 <= elapsed <= 20 + 1e-6:
        raise ValueError("Shot durations must total 10 to 20 seconds.")
    declared = source.get("duration_sec", elapsed)
    if type(declared) not in (int, float) or not math.isclose(declared, elapsed, rel_tol=0, abs_tol=1e-6):
        raise ValueError("duration_sec must match the sum of shots. Omit it to use that sum.")
    if rhythm == "beat":
        edges = _snap_edges(edges, beat_sec * fps / 2, minimum=round(fps / 4))
    timeline = []
    for scene, start, end in zip(scenes, edges, edges[1:]):
        native = SCENES[scene]
        marks = (0, *ACTION_CUES[scene], native)
        frames = [start + round(mark / native * (end - start)) for mark in marks]
        if rhythm == "beat":
            # Quarter-beat accents give fast type and light changes room inside a shot.
            frames = _snap_edges(frames, beat_sec * fps / 4)
        timeline.append({"scene": scene, "start": start, "end": end, "native": native,
                         "cues": list(zip(frames, marks)) if rhythm == "beat" else []})
    return timeline


def _logo_data(file):
    from PIL import Image

    try:
        with Image.open(file) as source:
            if source.format != "PNG" or max(source.size) > 4096:
                raise ValueError("use a PNG at most 4096 px on its longest side")
            logo = source.convert("RGBA")
        alpha = logo.getchannel("A")
        minimum, maximum = alpha.getextrema()
        if minimum == 255 or maximum < 128:
            raise ValueError("use a transparent background and a visible logo")
        logo = logo.crop(alpha.getbbox())
        logo.thumbnail((800, 400), Image.Resampling.LANCZOS)
        payload = BytesIO()
        logo.save(payload, format="PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(payload.getvalue()).decode("ascii")
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise ValueError(f"logo_png {file}: {exc}") from exc


def reel_config(source, asset_root=None):
    if source.get("style") != STYLE:
        raise ValueError(f"style must be {STYLE}.")
    if "brand_word" not in source:
        raise ValueError("brand_word is required.")
    defaults = json.loads((TEMPLATE / "study.json").read_text(encoding="utf-8"))
    config = {name: source.get(name, default) for name, default in defaults.items() if name != "$schema"}
    headlines = {"brand_word": 12, "type_word_1": 10, "type_word_2": 10, "flow_word": 8}
    captions = ("hud_title", "end_subtitle_left", "end_subtitle_right")
    for name, limit in {**headlines, **dict.fromkeys(captions, 48)}.items():
        value = config[name]
        if not isinstance(value, str) or len(value.upper()) > limit:
            raise ValueError(f"{name} must be a string of at most {limit} characters.")
        if name in headlines and not value.strip():
            raise ValueError(f"{name} must contain a word.")
    if not isinstance(config["theme"], str) or config["theme"] not in THEMES:
        raise ValueError("theme must be bauhaus_classic, industrial_red or cobalt_tech.")
    bpm, fps = config["bpm"], config["fps"]
    if type(bpm) not in (int, float) or not 90 <= bpm <= 160:
        raise ValueError("bpm must be a number from 90 to 160.")
    if type(fps) is not int or fps not in (30, 60):
        raise ValueError("fps must be 30 or 60.")
    rhythm = source.get("rhythm", "beat")
    if rhythm not in ("beat", "exact"):
        raise ValueError("rhythm must be beat or exact.")
    config["rhythm"] = rhythm
    timeline = _shot_timing(source, fps, bpm, rhythm)
    config["timeline"] = timeline
    config["duration_sec"] = timeline[-1]["end"] / fps

    mode = source.get("end_mode", "loop")
    if mode not in ("loop", "hold"):
        raise ValueError("end_mode must be loop or hold.")
    config["end_mode"] = mode
    artwork = source.get("end_artwork", "auto")
    if artwork not in ("auto", "kinetic-type", "motion-lockup"):
        raise ValueError("Unknown end_artwork.")
    config["end_artwork"] = artwork
    scenes = {shot["scene"] for shot in timeline}
    if "logo_png" in source:
        name = source["logo_png"]
        if not isinstance(name, str) or not name.strip() or Path(name).suffix.lower() != ".png":
            raise ValueError("logo_png must be a path to a local PNG.")
        if not scenes.intersection({"light", "end"}):
            raise ValueError("logo_png requires a light or end shot.")
        if asset_root is not None:
            config["logo_data"] = _logo_data(Path(asset_root) / name)
    if "grid_values" in source:
        values = source["grid_values"]
        if not isinstance(values, list) or not 2 <= len(values) <= 12 or any(
            type(v) not in (int, float) or not 0 <= v <= 1_000_000_000_000 for v in values
        ):
            raise ValueError("grid_values must hold 2–12 nonnegative numbers up to one trillion.")
        if "grid" not in scenes:
            raise ValueError("grid_values requires a grid shot.")
        config["grid_values"] = values
    return config


def frame_edges(config):
    return (0, *(shot["end"] for shot in config["timeline"]))
