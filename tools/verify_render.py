#!/usr/bin/env python3
"""Check an existing Blockbuster MP4 and optionally export a still from each act."""

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
import tempfile


WIDTH, HEIGHT, FPS = 1280, 720, 30
ACT_START_BEATS = (0, 15, 30, 81, 102)


def run_media_tool(*command: str) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    except FileNotFoundError as exc:
        raise ValueError(f"{command[0]} was not found on PATH.") from exc
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or f"exit code {exc.returncode}"
        raise ValueError(f"{command[0]} failed: {detail}") from exc
    return result.stdout


def read_storyboard(config: Path) -> tuple[int, float, list[str]]:
    data = json.loads(config.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("The storyboard must be a JSON object.")
    duration = float(data.get("duration_sec", 60.0))
    bpm = float(data.get("bpm", 128.0))
    if not math.isfinite(duration) or duration < 1 / FPS or not math.isfinite(bpm) or bpm <= 0:
        raise ValueError("Use a finite duration of at least one frame and a finite, positive BPM.")
    media = data.get("media")
    if not isinstance(media, list) or not media:
        raise ValueError("The storyboard needs a non-empty media list.")

    filenames = []
    for item in media:
        key = item.get("key") if isinstance(item, dict) else None
        if not isinstance(key, str) or not key.strip() or any(char in key for char in "/\\:"):
            raise ValueError("Each media item needs a non-empty filename key without path separators or colons.")
        filenames.append(f"{key}.jpg")
    return int(FPS * duration), bpm, filenames


def export_frames(video: Path, stream_index: int, frame_count: int, bpm: float, directory: Path) -> list[dict]:
    beat_frames = FPS * 60 / bpm
    boundaries = [min(frame_count, math.ceil(beat * beat_frames)) for beat in ACT_START_BEATS]
    boundaries.append(frame_count)
    directory.mkdir(parents=True, exist_ok=True)
    frames = []
    with tempfile.TemporaryDirectory(dir=directory) as staging:
        for act, (start, end) in enumerate(zip(boundaries, boundaries[1:]), start=1):
            if start >= end:
                continue
            frame = (start + end - 1) // 2
            seconds = frame / FPS
            filename = f"{video.stem}-act-{act:02d}.jpg"
            temporary = Path(staging) / filename
            run_media_tool(
                "ffmpeg", "-nostdin", "-v", "error", "-ss", f"{seconds:.9f}", "-i", str(video),
                "-map", f"0:{stream_index}", "-frames:v", "1", "-q:v", "3", "-update", "1", str(temporary),
            )
            if not temporary.is_file() or temporary.stat().st_size == 0:
                raise ValueError(f"FFmpeg did not export a frame for act {act}.")
            frames.append({"act": act, "time_sec": round(seconds, 6), "path": str(directory / filename)})
        for frame in frames:
            destination = Path(frame["path"])
            (Path(staging) / destination.name).replace(destination)
    return frames


def verify(config: Path, media: Path, video: Path, frames_dir: Path | None, report: dict) -> None:
    expected_frames, bpm, filenames = read_storyboard(config)
    expected_duration = expected_frames / FPS
    errors = report["errors"]
    report["expected"] = {"width": WIDTH, "height": HEIGHT, "fps": FPS, "duration_sec": expected_duration}
    for filename in dict.fromkeys(filenames):
        image = media / filename
        if not image.is_file() or image.stat().st_size == 0:
            errors.append(f"Missing or empty storyboard asset: {image}")

    if not video.is_file():
        raise ValueError(f"Video file does not exist: {video}")
    probe = json.loads(run_media_tool(
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=index,codec_type,width,height,avg_frame_rate,duration,channels:stream_disposition=attached_pic",
        "-of", "json", str(video),
    ))
    streams = probe.get("streams", [])
    picture = next((stream for stream in streams if stream.get("codec_type") == "video"
                    and not stream.get("disposition", {}).get("attached_pic")), None)
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    report["actual"] = {"audio_channels": audio.get("channels") if audio else None}
    if audio is None or audio.get("channels") != 2:
        errors.append("The render should contain a stereo audio track.")
    if picture is None:
        errors.append("No video stream was found.")
        return

    size = (picture.get("width"), picture.get("height"))
    rate = picture.get("avg_frame_rate", "0/0")
    duration = float(picture.get("duration") or probe.get("format", {}).get("duration") or "nan")
    report["actual"].update(width=size[0], height=size[1], fps=rate,
                            duration_sec=duration if math.isfinite(duration) else None)
    if size != (WIDTH, HEIGHT):
        errors.append(f"Expected {WIDTH}x{HEIGHT} video, found {size[0]}x{size[1]}.")
    try:
        observed_rate = Fraction(rate)
    except (ValueError, ZeroDivisionError, TypeError):
        observed_rate = None
    if observed_rate != FPS:
        errors.append(f"Expected {FPS} fps, found {rate}.")
    if not math.isfinite(duration) or abs(duration - expected_duration) > 1 / FPS + 0.000001:
        errors.append(f"Expected {expected_duration:.3f} s of video within one frame, found {duration:.3f} s.")
    if frames_dir is not None and not errors:
        report["frames"] = export_frames(video, picture["index"], expected_frames, bpm, frames_dir)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path, help="Storyboard JSON")
    parser.add_argument("--media", required=True, type=Path, help="Directory containing the storyboard JPEGs")
    parser.add_argument("--video", required=True, type=Path, help="Existing rendered MP4")
    parser.add_argument("--frames-dir", type=Path, help="Optional directory for one JPEG per act present")
    args = parser.parse_args()

    report = {"video": str(args.video.resolve()), "errors": [], "frames": []}
    try:
        verify(args.config.resolve(), args.media.resolve(), args.video.resolve(),
               args.frames_dir.resolve() if args.frames_dir else None, report)
    except (OSError, ValueError, TypeError, OverflowError) as exc:
        report["errors"].append(str(exc))
    report["ok"] = not report["errors"]
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
