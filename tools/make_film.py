"""Preflight, render and verify a film from prepared JPEGs and MP4s."""

import argparse
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SCORES = ("original", "archive")
FONT_ROLES = ("display", "mono", "cjk")


def run(script, *args):
    subprocess.run([sys.executable, str(ROOT / script), *map(str, args)], check=True)


def make_film(config, media, output, score, *, font_args=()):
    inputs = ("--config", config, "--media", media)
    run("tools/check_environment.py", *inputs, *font_args)
    run("core/render/render_blockbuster.py", *inputs, *font_args, "--output", output, "--score", score)
    run("tools/verify_render.py", *inputs, "--video", output, "--frames-dir", output.parent / "review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path, help="Path to the storyboard JSON")
    parser.add_argument("--media", type=Path, help="Prepared JPEG and MP4 directory (default: media/ beside the storyboard)")
    parser.add_argument("--output", type=Path, help="MP4 path (default: renders/ beside the storyboard)")
    parser.add_argument("--score", choices=SCORES, default="original")
    for role in FONT_ROLES:
        parser.add_argument(f"--font-{role}", type=Path, help=f"Override the {role} font")
    args = parser.parse_args()

    config = args.config.resolve()
    media = args.media or config.parent / "media"
    suffix = "-archive" if args.score == "archive" else ""
    output = (args.output or config.parent / "renders" / f"{config.stem}{suffix}.mp4").resolve()
    if output.suffix.lower() != ".mp4":
        parser.error("--output must end in .mp4")
    font_args = []
    for role in FONT_ROLES:
        font = getattr(args, f"font_{role}")
        if font is not None:
            font_args.extend((f"--font-{role}", font))
    try:
        make_film(config, media, output, args.score, font_args=font_args)
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"Film production stopped at {Path(exc.cmd[1]).name} (exit code {exc.returncode}).\n")
    except OSError as exc:
        parser.exit(1, f"Film production failed: {exc}\n")


if __name__ == "__main__":
    main()
