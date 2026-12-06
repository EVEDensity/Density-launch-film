---
name: blockbuster-promo-video
description: Storyboard, render, or verify a 128 BPM Blockbuster Promo Video. Use for launch films, brand promos, tech showcases, and recaps built from photo-driven chapters, a letter-mask opening, kinetic title cards, and a capsule-window finale.
---

# Blockbuster Promo Video

Run [scripts/locate_project.py](scripts/locate_project.py) with Python 3, using its absolute path relative to this Skill. It prints the library root. When the Skill is installed separately, set `DENSITY_FILM_ROOT` to an existing checkout, or clone `https://github.com/EVEDensity/Density-launch-film.git` into `~/Density-launch-film` if a checkout is needed. Read the following paths relative to the reported root.

- **Storyboard.** Use `styles/blockbuster-promo-video/STYLE.md` for the visual rules and beat map. Start from `styles/blockbuster-promo-video/templates/example_spacex_config.json` or the requested film’s existing storyboard. Verify real dates, metrics and milestones against sources before putting them on screen.
- **Render.** Read the Render section of `DIRECTOR.md`. Invoke `core/render/render_blockbuster.py` with explicit storyboard, JPEG directory and output paths. Use the original score by default. Pass `--score archive` for the Reel 01 alternate score and give the export its own filename.
- **Verify.** Follow the Verify section of `DIRECTOR.md` and run `tools/verify_render.py` with the same inputs and the exported MP4. Add `--frames-dir` for visual review. Check motion across the capsule finale when the brief calls for a montage.
- **Remotion.** For a requested Remotion composition with clips, use `styles/blockbuster-promo-video/templates/RemotionPromoSkeleton.tsx`.

Keep the film in the user’s chosen workspace. In this repository use `films/<slug>/`, with exports, previews and verification frames in its local `renders/`. When working from a separate installation, pass the external film’s paths to the same library tools.
