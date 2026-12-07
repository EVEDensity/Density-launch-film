"""Print the bundled library or an explicitly selected developer checkout."""

import os
from pathlib import Path


if __name__ == "__main__":
    bundled = Path(__file__).resolve().parents[1] / "runtime"
    root = Path(os.environ.get("DENSITY_FILM_ROOT") or bundled).expanduser().resolve()
    if not (root / "core/render/render_blockbuster.py").is_file():
        raise SystemExit(f"Density runtime not found at {root}")
    print(root)
