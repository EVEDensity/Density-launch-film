---
name: blockbuster-promo-video
description: Storyboard, render, or verify a 128 BPM Blockbuster Promo Video. Use for launch films, brand promos, tech showcases, and recaps built from photo-driven chapters, a letter-mask opening, kinetic title cards, and a capsule-window finale.
---

# Blockbuster Promo Video

The skill folder contains the scripts, references, and templates. Resolve those paths from the directory containing this `SKILL.md`. Resolve the storyboard, media, and output from the selected film directory. Use explicit paths for the script and its inputs so the command works from any working directory. In the Density repository, each film lives in `films/<slug>/` and its generated outputs go under its local `renders/` directory.

## Choose the workflow

- **Storyboard or adapt the style.** Read the visual rules and beat map, then use the example storyboard for the available fields. Verify any real dates, metrics, and milestones before they appear on screen. [Style reference](references/style.md) · [Storyboard example](templates/example_spacex_config.json)
- **Render an existing storyboard.** Follow the production reference for filenames, dependencies, and the renderer command. The renderer uses the original score by default. Pass `--score archive` when the brief selects the alternate score or requests an A/B comparison. Write each export to a distinct path in the film's output directory. [Production reference](references/production.md#render)
- **Review an existing render.** Run `verify_render.py` with the film's storyboard, media directory, and MP4. Add `--frames-dir` when visual review would help. [Verification workflow](references/production.md#verify)

The local Python workflow takes JPEGs as visual input. For an explicitly requested Remotion project with video clips, use the separate [Remotion starter](templates/RemotionPromoSkeleton.tsx).
