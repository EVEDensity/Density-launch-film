"""Print the location of the installed runtime or source checkout."""

import os
from pathlib import Path


if __name__ == "__main__":
    bundled = Path(__file__).resolve().parents[1] / "runtime"
    renderer = "core/render/render_blockbuster.py"
    inferred = bundled if (bundled / renderer).is_file() else bundled.parent / "../../.."
    override = os.environ.get("DENSITY_VIDEO_ROOT") or os.environ.get("DENSITY_FILM_ROOT")
    root = Path(override or inferred).expanduser().resolve()
    if not (root / renderer).is_file():
        raise SystemExit(f"Density runtime not found at {root}")
    print(root)
