"""Sync the self-contained runtime from the library, or check for release drift."""

import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "plugin/skills/blockbuster-promo-video/runtime"
SOURCES = [
    "LICENSE", "NOTICE", "requirements.txt", "DIRECTOR.md",
    "core/render/*.py", "tools/check_environment.py", "tools/fetch_media.py", "tools/verify_render.py",
    "styles/blockbuster-promo-video/STYLE.md", "styles/blockbuster-promo-video/templates/study.json",
    "styles/blockbuster-promo-video/templates/media/*.jpg",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    expected = {path.relative_to(ROOT) for pattern in SOURCES for path in ROOT.glob(pattern)}
    extra = {p.relative_to(BUNDLE) for p in BUNDLE.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts} - expected
    if extra:
        parser.exit(1, f"Unexpected files in the distribution: {sorted(map(str, extra))}\n")
    stale = []
    for relative in sorted(expected):
        src, dst = ROOT / relative, BUNDLE / relative
        if dst.is_file() and src.read_bytes() == dst.read_bytes():
            continue
        if check:
            stale.append(str(relative))
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
    if stale:
        parser.exit(1, f"Run tools/package_skill.py to refresh: {', '.join(stale)}\n")


if __name__ == "__main__":
    main()
