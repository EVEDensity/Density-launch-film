"""Render and verify a 15-second film using the bundled JPEGs."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "styles/blockbuster-promo-video/templates"


def run(script, *args):
    subprocess.run([sys.executable, str(ROOT / script), *map(str, args)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Output folder for the sample MP4 and review frames")
    parser.add_argument("--score", choices=("original", "archive"), default="original")
    args = parser.parse_args()
    out = args.out.resolve()
    video = out / f"density-smoke-{args.score}.mp4"

    try:
        storyboard = json.loads((STARTER / "study.json").read_text(encoding="utf-8"))
        storyboard.update(duration_sec=15, bpm=120)
        with TemporaryDirectory(prefix="density-smoke-") as temp:
            config = Path(temp) / "study.json"
            config.write_text(json.dumps(storyboard), encoding="utf-8")
            inputs = ("--config", config, "--media", STARTER / "media")
            run("tools/check_environment.py", *inputs)
            run("core/render/render_blockbuster.py", *inputs, "--output", video, "--score", args.score)
            run("tools/verify_render.py", *inputs, "--video", video, "--frames-dir", out / "review")
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"Smoke test stopped at {Path(exc.cmd[1]).name} (exit code {exc.returncode}).\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Smoke test failed: {exc}\n")


if __name__ == "__main__":
    main()
