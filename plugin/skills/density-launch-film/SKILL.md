---
name: density-launch-film
description: Create, retime or verify five-act launch films from JPEGs, short MP4 clips and a JSON storyboard. Supports product launches, teasers and year-in-review reels, adjustable duration and BPM, and two stereo scores. 用 JPEG 照片、MP4 短片和 JSON 分镜制作、调整或验收发布片、预告与年度回顾。
license: Apache-2.0
compatibility: Requires a shell with Python 3.10+ or uv, FFmpeg with libx264 and AAC, ffprobe, and fonts covering the storyboard text. First-time dependency installation and online media lookup require network access. Local rendering works offline after setup.
---

# Density Launch Film

[Apache 2.0 license](../../../LICENSE) · [Copyright and scope](../../../NOTICE)

In a clone of Density Launch Film, run the commands from the repository root. For a standalone installation, run them from the `runtime/` directory beside this file. Keep the film's workspace outside the installed runtime and quote paths that contain spaces. [Production guide](../../../DIRECTOR.md)

- **Try the skill.** Run `tools/smoke_test.py` with the bundled JPEGs to verify a 15-second sample. Use the first-run setup if the Agent's shell lacks media tools or fonts. [First run](../../../DIRECTOR.md#first-run)
- **Write the storyboard.** Start from the film's own JSON or the template. Set `duration_sec` and `bpm` from the brief. The defaults are 60 seconds and 128 BPM. The Blockbuster preset reflows all five acts at 1280×720 and 30 fps. Shorten copy and reduce chapters for shorter films. [Template](../../../styles/blockbuster-promo-video/templates/study.json) · [Storyboard fields](../../../DIRECTOR.md#storyboard) · [JSON Schema](../../../styles/blockbuster-promo-video/templates/storyboard.schema.json) · [Beat map](../../../styles/blockbuster-promo-video/STYLE.md)
- **Select and credit the media.** Use the user's files or URLs for specified shots. Verify on-screen claims, use licensed sources, and review candidates at the intended crop. Keep approved JPEGs, MP4s and their credits together. Set `format` to `"mp4"` for prepared clips, with optional `start_sec` and `end_sec` to trim the source. [Media preparation](../../../DIRECTOR.md#prepare-media)
- **Preflight, render and review.** Run `tools/make_film.py --config <storyboard>` from the repository or bundled runtime. It checks the storyboard, fonts and local assets, then writes the MP4 and five review frames to the film's `renders/`. Pass `--score archive` for the alternate mix. Confirm `"ok": true` and review trim points, readability, the blackout and reveal, and the last seconds of the capsule before handing over the MP4. [Render](../../../DIRECTOR.md#render) · [Verify](../../../DIRECTOR.md#verify)
