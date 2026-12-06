"""Print the Density film library root for a repository or installed Skill."""

import os
from pathlib import Path
import sys


def is_library(root: Path) -> bool:
    return all((root / name).is_file() for name in (
        "DIRECTOR.md",
        "core/render/render_blockbuster.py",
        "styles/blockbuster-promo-video/STYLE.md",
        "tools/verify_render.py",
    ))


def main() -> int:
    override = os.environ.get("DENSITY_FILM_ROOT")
    if override:
        candidates = [Path(override).expanduser().resolve()]
    else:
        cwd = Path.cwd()
        candidates = [cwd, *cwd.parents, *Path(__file__).resolve().parents,
                      Path.home() / "Density-launch-film"]
    for root in candidates:
        if is_library(root):
            print(root)
            return 0
    print("Set DENSITY_FILM_ROOT to the Density-launch-film checkout, or clone "
          "https://github.com/EVEDensity/Density-launch-film.git into ~/Density-launch-film.",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
