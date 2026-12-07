---
name: blockbuster-promo-video
description: Create or verify a photo promo in Density's five-act Blockbuster style, with adjustable duration and BPM, landscape 1280×720 and 30 fps, with the original or Archive stereo score.
---

# Blockbuster Promo Video

[Apache 2.0 license](runtime/LICENSE) · [Copyright and scope](runtime/NOTICE)

The complete Python renderer, verifier, fetching tool, dependencies, guide, and offline starter are under [runtime/](runtime/) beside this file. Resolve paths from this Skill when installed. Keep the film workspace and exports separate from the installed runtime.

- **Storyboard.** Read the [style and beat map](runtime/styles/blockbuster-promo-video/STYLE.md). Start from the [neutral storyboard](runtime/styles/blockbuster-promo-video/templates/study.json) and its two bundled abstract JPEGs, or use the selected film’s own JSON and images. Set duration_sec and bpm from the brief (defaults 60 s and 128 BPM). The five acts reflow together at 1280×720 and 30 fps. For short films, reduce chapter count and copy until each can be read on playback.
- **Prepare media.** For a new subject, research its factual claims online and write a specific image query for each shot. Fetch licensed candidates and open the actual images before rendering. When a result misses the shot, refine that query or supply a verified source. Use files or URLs the user specified in preference to search for those shots. Use the bundled graphics only for an explicit demo. Keep the selected JPEGs and credits to reproduce later versions. [Media commands](runtime/DIRECTOR.md#prepare-media)
- **Render and verify.** On a new machine run the [environment check](runtime/DIRECTOR.md#first-run). Follow the [commands](runtime/DIRECTOR.md#render). Use the original score by default or pass `--score archive` for the alternate arrangement. Give each export its own filename. Run the [verifier](runtime/DIRECTOR.md#verify) on the finished MP4; watch the final seconds to check a requested montage.

Inside the film repository use `films/<slug>/renders/` for local outputs, ending previews and review frames. From a standalone installation use the chosen film workspace.
