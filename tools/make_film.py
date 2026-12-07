"""Preflight, render and verify a Blockbuster film or a Bauhaus 3D reel."""

import argparse
from pathlib import Path
import subprocess
import sys

from case_catalog import LEGACY_STYLE, read_catalog, select_case
from render_bauhaus_3d import make_reel
from bauhaus import STYLE as BAUHAUS_STYLE, reel_config
from storyboard import load_config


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
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--config", type=Path, help="Path to the storyboard JSON")
    source.add_argument("--case", help="Curated case ID from the gallery; use --output in your workspace")
    parser.add_argument("--media", type=Path, help="Prepared JPEG and MP4 directory (default: media/ beside the storyboard)")
    parser.add_argument("--output", type=Path, help="MP4 path (default: renders/ beside the storyboard)")
    parser.add_argument("--score", help="Override the selected style's default soundtrack where available")
    for role in FONT_ROLES:
        parser.add_argument(f"--font-{role}", type=Path, help=f"Override the {role} font")
    args = parser.parse_args()

    catalog = read_catalog()
    if args.case:
        if not args.output:
            parser.error("--case requires --output pointing to an MP4 in your workspace")
        try:
            case, _ = select_case(catalog, args.case, args.score)
        except ValueError as exc:
            parser.error(str(exc))
        config = ROOT / case["storyboard"]
    else:
        config = args.config.resolve()
    media = args.media or config.parent / "media"
    font_args = []
    for role in FONT_ROLES:
        font = getattr(args, f"font_{role}")
        if font is not None:
            font_args.extend((f"--font-{role}", font))
    try:
        storyboard = load_config(config)
        style_id = storyboard.get("style", LEGACY_STYLE)
        style = catalog["styles"].get(style_id)
        if not style or style_id not in (BAUHAUS_STYLE, LEGACY_STYLE):
            parser.error(f"Unsupported storyboard style: {style_id!r}")
        score = args.score if args.score is not None else style["default_score"]
        if score not in style["scores"]:
            parser.error(f"{style_id} accepts --score {', '.join(style['scores'])}")
        suffix = f"-{score}" if score != style["default_score"] else ""
        output = (args.output or config.parent / "renders" / f"{config.stem}{suffix}.mp4").resolve()
        if output.suffix.lower() != ".mp4":
            parser.error("--output must end in .mp4")
        if style_id == BAUHAUS_STYLE:
            if args.media or font_args:
                parser.error("Use the Bauhaus storyboard to customize its graphics.")
            make_reel(reel_config(storyboard, config.parent), output)
        else:
            make_film(config, media, output, score, font_args=font_args)
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"Film production stopped at {Path(exc.cmd[1]).name} (exit code {exc.returncode}).\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Film production failed: {exc}\n")


if __name__ == "__main__":
    main()
