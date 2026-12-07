"""Check the machine used to produce and verify a Density film."""

import argparse
from importlib.util import find_spec
from pathlib import Path
import subprocess
import sys


def media_tools(verify=True):
    for command in (("ffmpeg", "ffprobe") if verify else ("ffmpeg",)):
        try:
            subprocess.run([command, "-version"], check=True, stdout=subprocess.DEVNULL)
        except FileNotFoundError:
            raise ValueError(f"{command} was not found on PATH. Install FFmpeg and start a new terminal.") from None
    encoders = subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True, errors="replace")
    names = {fields[1] for line in encoders.splitlines() if len(fields := line.split()) >= 2}
    for codec in ("libx264", "aac"):
        if codec not in names:
            raise ValueError(f"Install an FFmpeg build containing the {codec} encoder.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="Validate this storyboard and its fonts")
    parser.add_argument("--media", type=Path, help="Also check the storyboard JPEGs and MP4s in this directory")
    for role in ("display", "mono", "cjk"):
        parser.add_argument("--font-" + role)
    args = parser.parse_args()
    if args.media is not None and args.config is None:
        parser.error("--media requires --config.")
    if sys.version_info < (3, 10):
        parser.exit(1, "Use Python 3.10 or later.\n")
    missing = [name for name in ("numpy", "PIL", "fontTools") if find_spec(name) is None]
    if missing:
        parser.exit(1, f"Missing {missing}. Install requirements.txt with this interpreter: {sys.executable}\n")
    try:
        if args.config:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core/render"))
            from clips import check_clip
            from fonts import storyboard_fonts
            from photos import read_photo
            from storyboard import load_config, validate_storyboard

            cfg = load_config(args.config)
            timeline, entries = validate_storyboard(cfg)
            print("Fonts:", *storyboard_fonts(cfg, args), sep="\n")
            print("Act start frames:", *timeline.frame_edges[:-1])
            if args.media is not None:
                for entry in entries:
                    path = args.media / entry.filename
                    if entry.format == "mp4":
                        check_clip(path, entry)
                    else:
                        read_photo(path)
                print(f"Checked {len(entries)} storyboard assets.")
        media_tools()
    except (OSError, ValueError, OverflowError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Environment check failed: {exc}\n")
    print("Python dependencies, FFmpeg encoders and ffprobe are available.")


if __name__ == "__main__":
    main()
