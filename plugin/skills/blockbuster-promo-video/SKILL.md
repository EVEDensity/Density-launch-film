---
name: blockbuster-promo-video
description: Create or verify a 60-second photo promo in Density's five-act Blockbuster style, at 128 BPM, landscape 1280×720 and 30 fps, with the original or Archive stereo score.
---

# Blockbuster Promo Video

The complete Python renderer, verifier, fetching tool, dependencies, guide, and offline starter are under [runtime/](runtime/) beside this file. Resolve paths from this Skill when installed. Keep the film workspace and exports separate from the installed runtime.

- **Storyboard.** Read the [style and beat map](runtime/styles/blockbuster-promo-video/STYLE.md). Start from the [neutral storyboard](runtime/styles/blockbuster-promo-video/templates/study.json) and its two bundled abstract JPEGs, or use the selected film’s own JSON and images. The preset is 60 s, 128 BPM, 1280×720, 30 fps. Surface a format mismatch before production.
- **Prepare media.** Use local JPEGs or follow the [credited media workflow](runtime/DIRECTOR.md#prepare-media). Verify subject, attribution, and any real claims before export.
- **Render and verify.** Follow the [commands](runtime/DIRECTOR.md#render). Use the original score by default or pass `--score archive` for the alternate arrangement. Give each export its own filename. Run the [verifier](runtime/DIRECTOR.md#verify) on the finished MP4; watch the final seconds to check a requested montage.

Inside the film repository use `films/<slug>/renders/` for local outputs, ending previews and review frames. From a standalone installation use the chosen film workspace.
