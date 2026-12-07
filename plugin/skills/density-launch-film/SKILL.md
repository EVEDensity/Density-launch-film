---
name: density-launch-film
description: Create, retime or verify five-act launch films and cinematic photo teasers from JPEGs and a JSON storyboard. Supports product launches and year-in-review reels, adjustable duration and BPM, and two stereo scores. 用 JPEG 照片和 JSON 分镜制作、调整或验收发布片、照片预告与年度回顾。
license: Apache-2.0
compatibility: Requires a shell with Python 3.10+ or uv, FFmpeg with libx264 and AAC, ffprobe, and fonts covering the storyboard text. First-time dependency installation and online media lookup require network access. Local rendering works offline after setup.
---

# Density Launch Film

[Apache 2.0 license](runtime/LICENSE) · [Copyright and scope](runtime/NOTICE)

In a clone of Density Launch Film, run the commands from the repository root. For a standalone installation, run them from the `runtime/` directory beside this file. Keep the film's workspace outside the installed runtime and quote paths that contain spaces. [Production guide](runtime/DIRECTOR.md)

- **Try the skill.** Run `tools/smoke_test.py` with the bundled JPEGs to verify a 15-second sample. Use the first-run setup if the Agent's shell lacks media tools or fonts. [First run](runtime/DIRECTOR.md#first-run)
- **Write the storyboard.** Start from the film's own JSON or [the template](runtime/styles/blockbuster-promo-video/templates/study.json). Set `duration_sec` and `bpm` from the brief. The defaults are 60 seconds and 128 BPM. The Blockbuster preset reflows all five acts at 1280×720 and 30 fps. Shorten copy and reduce chapters for shorter films. [Storyboard fields](runtime/DIRECTOR.md#storyboard) · [JSON Schema](runtime/styles/blockbuster-promo-video/templates/storyboard.schema.json) · [Beat map](runtime/styles/blockbuster-promo-video/STYLE.md)
- **Select and credit the images.** Use the user's files or URLs for specified shots. For a new subject, verify on-screen claims, search for licensed images by shot, and open each candidate at the intended crop. Refine a query or select a verified source if the subject misses the shot. Keep approved JPEGs and their credits together. [Media preparation](runtime/DIRECTOR.md#prepare-media)
- **Preflight, render and review.** Run `tools/make_film.py --config <storyboard>` from the repository or bundled runtime. It checks the storyboard, fonts and local JPEGs, then writes the MP4 and five review frames to the film's `renders/`. Pass `--score archive` for the alternate mix. Confirm `"ok": true` and review readability, the blackout and reveal, and the last seconds of the photo montage before handing over the MP4. [Render](runtime/DIRECTOR.md#render) · [Verify](runtime/DIRECTOR.md#verify)
