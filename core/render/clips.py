"""Decode trimmed MP4s as frame sequences for the storyboard renderer."""

import math
import subprocess


def _decode(path, start_sec, *options):
    args = [
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-abort_on", "empty_output",
        "-ss", str(start_sec), "-f", "mov", "-protocol_whitelist", "file", "-i", str(path),
        "-map", "0:V:0", "-an", *options,
    ]
    try:
        subprocess.run(args, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        raise ValueError("ffmpeg was not found on PATH. Install FFmpeg and start a new terminal.") from None
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or f"FFmpeg exit code {exc.returncode}"
        raise ValueError(f"Invalid storyboard MP4 {path} at {start_sec:g} s: {detail}") from exc


def check_clip(path, entry):
    """Check for a decodable frame inside the requested interval."""
    trim = _trim(entry)
    filters = ("-vf", trim) if trim else ()
    _decode(path, entry.start_sec, *filters, "-frames:v", "1", "-f", "null", "-")


def _trim(entry):
    if entry.end_sec is not None:
        return f"trim=end={entry.end_sec - entry.start_sec:.9f}"
    return ""


def clip_frames(path, entry, directory, *, width, height, fps, limit):
    """Store frames on disk so the renderer can reuse each clip across acts."""
    if entry.end_sec is not None:
        seconds = entry.end_sec - entry.start_sec
        if seconds < limit / fps:
            limit = max(1, math.ceil(seconds * fps - 1e-9))
    directory.mkdir()
    # Center-crop in display coordinates to account for non-square source pixels.
    crop_width = f"max(1,min(iw,ih*{width}/{height}/sar))"
    crop_height = f"max(1,min(ih,iw*sar*{height}/{width}))"
    filters = [
        _trim(entry),
        f"fps={fps}:start_time=0:round=up:eof_action=pass",
        f"crop='{crop_width}':'{crop_height}':exact=1",
        f"scale={width}:{height}:flags=bicubic",
        "setsar=1",
    ]
    _decode(path, entry.start_sec, "-vf", ",".join(filter(None, filters)), "-frames:v", str(limit),
            "-q:v", "3", str(directory / "%06d.jpg"))
    return tuple(sorted(directory.glob("*.jpg")))
