"""Check the machine used to produce and verify a Density film."""

import argparse
from importlib.util import find_spec
import json
from pathlib import Path
import subprocess
import sys


def media_tools(verify=True):
    for command in (("ffmpeg", "ffprobe") if verify else ("ffmpeg",)):
        subprocess.run([command, "-version"], check=True, stdout=subprocess.DEVNULL)
    encoders = subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True, errors="replace")
    names = {fields[1] for line in encoders.splitlines() if len(fields := line.split()) >= 2}
    for codec in ("libx264", "aac"):
        if codec not in names:
            raise ValueError(f"Install an FFmpeg build containing the {codec} encoder.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="Also check fonts against this storyboard")
    for role in ("display", "mono", "cjk"):
        parser.add_argument("--font-" + role)
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.exit(1, "Use Python 3.10 or later.\n")
    missing = [name for name in ("numpy", "PIL", "fontTools") if find_spec(name) is None]
    if missing:
        parser.exit(1, f"Missing {missing}. Install requirements.txt with this interpreter: {sys.executable}\n")
    try:
        media_tools()
        if args.config:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core/render"))
            from fonts import storyboard_fonts
            from storyboard import check_format
            cfg = json.loads(args.config.read_text(encoding="utf-8"))
            timeline = check_format(cfg)
            print("Fonts:", *storyboard_fonts(cfg, args), sep="\n")
            print("Act start frames:", *timeline.frame_edges[:-1])
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Environment check failed: {exc}\n")
    print("Python dependencies, FFmpeg encoders and ffprobe are available.")


if __name__ == "__main__":
    main()
