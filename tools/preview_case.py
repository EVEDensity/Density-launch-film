"""Render a curated excerpt at its original timestamps and match audition loudness."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from case_catalog import ROOT, read_catalog, select_case
from render_bauhaus_3d import build_preview, frame_edges, reel_config, render_mp4, synthesize_score
from bauhaus import STYLE as BAUHAUS_STYLE
from storyboard import load_config


def audition(video, audio_args, destination):
    """Two-pass loudness normalisation of this exact excerpt; copy the picture."""
    target = "loudnorm=I=-18:TP=-1.5:LRA=11"
    common = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats"]
    measurement = subprocess.run([*common, *audio_args, "-map", "0:a:0", "-af",
                                  target + ":print_format=json", "-f", "null", "-"],
                                 check=True, stderr=subprocess.PIPE, text=True, errors="replace")
    report = measurement.stderr
    stats = json.loads(report[report.rindex("{"):report.rindex("}") + 1])
    settings = (f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
                f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
                f":offset={stats['target_offset']}:linear=true")
    subprocess.run([*common, "-loglevel", "error", "-y", "-i", str(video), *audio_args,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", target + settings,
                    "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    str(destination)], check=True)


def preview(case, scores, out):
    config = ROOT / case["storyboard"]
    start, end = case["preview_sec"]
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as temp:
        work = Path(temp)
        picture = work / "picture.mp4"
        if case["style"] == BAUHAUS_STYLE:
            reel = reel_config(load_config(config), config.parent)
            edges = frame_edges(reel)
            fps = reel["fps"]
            first, stop = round(start * fps), round(end * fps)
            if not 0 <= first < stop <= edges[-1]:
                raise ValueError("Case preview is outside the storyboard")
            html = work / "preview.html"
            build_preview(reel, html)
        pending = []
        for score in scores:
            if case["style"] == BAUHAUS_STYLE:
                wave = work / "score.wav"
                synthesize_score(str(wave), reel)
                if not picture.exists():
                    render_mp4(reel, edges, html, wave, picture, frame_range=(first, stop))
                audio_args = ["-ss", str(first / fps), "-t", str((stop - first) / fps), "-i", str(wave)]
            else:
                subprocess.run([sys.executable, str(ROOT / "core/render/render_blockbuster.py"),
                                "--config", str(config), "--media", str(config.parent / "media"),
                                "--output", str(picture), "--score", score, "--excerpt",
                                str(start), str(end)], check=True)
                audio_args = ["-i", str(picture)]
            suffix = "" if case["style"] == BAUHAUS_STYLE else f"-{score}"
            result = work / f"{case['id']}{suffix}.mp4"
            audition(picture, audio_args, result)
            pending.append(result)
        for result in pending:
            print(result.replace(out / result.name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, help="Case ID from the gallery")
    parser.add_argument("--out", required=True, type=Path, help="Local preview directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--score", help="Override the selected style's default soundtrack where available")
    mode.add_argument("--compare", action="store_true", help="Export all compatible scores")
    args = parser.parse_args()
    try:
        case, style = select_case(read_catalog(), args.case, args.score)
        score = args.score if args.score is not None else style["default_score"]
        scores = list(style["scores"]) if args.compare else [score]
        preview(case, scores, args.out.resolve())
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Preview failed: {exc}\n")


if __name__ == "__main__":
    main()
