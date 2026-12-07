---
name: density-video
description: Create, retime or verify Blockbuster launch films from JPEGs and MP4 clips, or direct Bauhaus 3D reels with ordered shots, logo particles and data grids. 用照片和短片制作发布片与年度回顾，或编排带 Logo 粒子和数据网格的包豪斯 3D 动效短片。
license: Apache-2.0
metadata:
  compatibility: Requires Python 3.10+ or uv, FFmpeg with libx264 and AAC, ffprobe, and fonts covering the storyboard text. Bauhaus MP4 export also requires Playwright Chromium with WebGL. Local rendering works offline after setup.
---

# Density-video

Start with the [case gallery](../../../styleboard/README.md) or its [machine-readable index](../../../styleboard/catalog.json). For a new brief, search with `python tools/case_catalog.py --query "<brief>"`. Offer the closest examples with their visual differences and input needs. For an ambiguous recap, show both the photo montage and the data grid. Let the user choose, or pick on their behalf if they ask you to. An explicit case and score are already a selection.

To audition a case before rendering, run `python tools/preview_case.py --case <id> --out <workspace>/renders/preview`. Use its style's requirements and Chromium for Bauhaus. Add `--compare` for matching excerpts at the same target loudness. For a brand reveal with C's rhythm, use case `brand-reveal` and score `groove`. Show the local preview if requested. Once selected, pass the same IDs to `python tools/make_film.py --case <id> --score <score> --output <workspace>/renders/film.mp4`. For a personalized edit, copy the indexed storyboard and its referenced inputs to the film workspace before editing, then use `--config` with the chosen score. Keep the original score when the user selects only a case.

[Apache 2.0 license](../../../LICENSE) · [Copyright and scope](../../../NOTICE)

In a clone of Density-video, run the commands from the repository root. For a standalone installation, run them from the `runtime/` directory beside this file. Keep the film's workspace outside the installed runtime and quote paths that contain spaces. [Production guide](../../../DIRECTOR.md)

Use **Bauhaus 3D Reel** for procedural graphics. Set `"style": "bauhaus-3d-reel"`. Choose the shots and ending that serve the brief. Author fast cuts with `shots[].beats` and use 60 fps when possible. Use an authorized transparent PNG for a logo reveal, or supplied values for a data grid. Run `tools/make_film.py --config <storyboard>` with the Bauhaus dependencies. Add `--score groove` for version C's offbeat bass, rim hits and final brand accent. Play the MP4 with audio to review the cut accents, the motion within each shot and the final hold or loop seam. [Bauhaus workflow](../../../styles/bauhaus-3d-reel/STYLE.md) · [Default sequence](../../../styles/bauhaus-3d-reel/templates/study.json)

Use **Blockbuster** for a five-act narrative built from photos and clips.

- **Try the skill.** Run `tools/smoke_test.py` with the bundled JPEGs to verify a 15-second sample. Use the first-run setup if the Agent's shell lacks media tools or fonts. [First run](../../../DIRECTOR.md#first-run)
- **Write the storyboard.** Start from the film's own JSON or the template. Set `duration_sec` and `bpm` from the brief. The defaults are 60 seconds and 128 BPM. The Blockbuster preset reflows all five acts at 1280×720 and 30 fps. Shorten copy and reduce chapters for shorter films. [Template](../../../styles/blockbuster-promo-video/templates/study.json) · [Storyboard fields](../../../DIRECTOR.md#storyboard) · [JSON Schema](../../../styles/blockbuster-promo-video/templates/storyboard.schema.json) · [Beat map](../../../styles/blockbuster-promo-video/STYLE.md)
- **Select and credit the media.** Use the user's files or URLs for specified shots. Verify on-screen claims, use licensed sources, and review candidates at the intended crop. Keep approved JPEGs, MP4s and their credits together. Set `format` to `"mp4"` for prepared clips, with optional `start_sec` and `end_sec` to trim the source. [Media preparation](../../../DIRECTOR.md#prepare-media)
- **Preflight, render and review.** Run `tools/make_film.py --config <storyboard>` from the repository or bundled runtime. It checks the storyboard, fonts and local assets, then writes the MP4 and five review frames to the film's `renders/`. Pass `--score archive` for the alternate mix. Confirm `"ok": true` and review trim points, readability, the blackout and reveal, and the last seconds of the capsule before handing over the MP4. [Render](../../../DIRECTOR.md#render) · [Verify](../../../DIRECTOR.md#verify)
