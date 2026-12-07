---
name: density-video
description: Create, retime or verify Blockbuster launch films from JPEGs and MP4 clips, or direct Bauhaus 3D reels with ordered shots, logo particles and data grids. 用照片和短片制作发布片与年度回顾，或编排带 Logo 粒子和数据网格的包豪斯 3D 动效短片。
license: Apache-2.0
metadata:
  compatibility: Requires Python 3.10+ or uv, FFmpeg with libx264 and AAC, ffprobe, and fonts covering the storyboard text. Bauhaus MP4 export also requires Playwright Chromium with WebGL. Local rendering works offline after setup.
---

# Density-video

## Choose a style first

For a first-use walkthrough or a new film without a selected style or case, present exactly these two numbered options. Use `python tools/case_catalog.py --styles` to show the installed style menu.

1. **Blockbuster** (`blockbuster-promo-video`) — five-act editing from photos and video clips.
2. **Bauhaus 3D Reel** (`bauhaus-3d-reel`) — procedural motion graphics with geometry, logo particles and data grids.

Ask for 1 or 2 and wait. Keep case names, soundtrack variants and ending options for the chosen branch. A brief like “annual recap” can inform a style recommendation while the menu still has two options. If the user already names a style or case, start at that branch. Choose on their behalf only when asked. Requests to verify an existing film, render the bundled smoke sample or render an explicit storyboard go straight to that task.

## Choose a case within the selected style

Run `python tools/case_catalog.py --style <style-id> --query "<brief>"` to find cases inside the chosen branch. Omit `--query` to list that branch. Use the [case gallery](../../../styleboard/README.md) or [catalog](../../../styleboard/catalog.json) for input requirements and compatible scores. Keep the chosen style when adjusting the case, ending or score unless the user asks to switch styles.

To audition the chosen case, run `python tools/preview_case.py --case <id> --out <workspace>/renders/preview`. Use its style's requirements and Chromium for Bauhaus. Add `--compare` for matching excerpts at the same target loudness. For a brand reveal with C's rhythm, use case `brand-reveal` and score `groove`. In a guided selection, show the local preview and wait for the user's go-ahead before rendering the full film. An explicit request to render a specific case can proceed directly when it does not include a preview or approval step. Use the same case and score with `python tools/make_film.py --case <id> --score <score> --output <workspace>/renders/film.mp4`. Use the original score by default. For a personalized edit, copy the indexed storyboard and its referenced inputs to the film workspace before editing, then use `--config` with the chosen score.

[Apache 2.0 license](../../../LICENSE) · [Copyright and scope](../../../NOTICE)

In a clone of Density-video, run the commands from the repository root. For a standalone installation, run them from the `runtime/` directory beside this file. Keep the film's workspace outside the installed runtime and quote paths that contain spaces. [Production guide](../../../DIRECTOR.md)

Use **Bauhaus 3D Reel** for procedural graphics. Set `"style": "bauhaus-3d-reel"`. Choose the shots and ending that serve the brief. Author fast cuts with `shots[].beats` and use 60 fps when possible. Use an authorized transparent PNG for a logo reveal, or supplied values for a data grid. Run `tools/make_film.py --config <storyboard>` with the Bauhaus dependencies. Add `--score groove` for version C's offbeat bass, rim hits and final brand accent. Play the MP4 with audio to review the cut accents, the motion within each shot and the final hold or loop seam. [Bauhaus workflow](../../../styles/bauhaus-3d-reel/STYLE.md) · [Default sequence](../../../styles/bauhaus-3d-reel/templates/study.json)

Use **Blockbuster** for a five-act narrative built from photos and clips.

- **Try the skill.** Run `tools/smoke_test.py` with the bundled JPEGs to verify a 15-second sample. Use the first-run setup if the Agent's shell lacks media tools or fonts. [First run](../../../DIRECTOR.md#first-run)
- **Write the storyboard.** Start from the film's own JSON or the template. Set `duration_sec` and `bpm` from the brief. The defaults are 60 seconds and 128 BPM. The Blockbuster preset reflows all five acts at 1280×720 and 30 fps. Shorten copy and reduce chapters for shorter films. [Template](../../../styles/blockbuster-promo-video/templates/study.json) · [Storyboard fields](../../../DIRECTOR.md#storyboard) · [JSON Schema](../../../styles/blockbuster-promo-video/templates/storyboard.schema.json) · [Beat map](../../../styles/blockbuster-promo-video/STYLE.md)
- **Select and credit the media.** Use the user's files or URLs for specified shots. Verify on-screen claims, use licensed sources, and review candidates at the intended crop. Keep approved JPEGs, MP4s and their credits together. Set `format` to `"mp4"` for prepared clips, with optional `start_sec` and `end_sec` to trim the source. [Media preparation](../../../DIRECTOR.md#prepare-media)
- **Preflight, render and review.** Run `tools/make_film.py --config <storyboard>` from the repository or bundled runtime. It checks the storyboard, fonts and local assets, then writes the MP4 and five review frames to the film's `renders/`. Pass `--score archive` for the alternate mix. Confirm `"ok": true` and review trim points, readability, the blackout and reveal, and the last seconds of the capsule before handing over the MP4. [Render](../../../DIRECTOR.md#render) · [Verify](../../../DIRECTOR.md#verify)
