---
name: density-launch-film
description: Create or verify five-act launch films and cinematic photo teasers from JPEGs and a JSON storyboard. Adjust the duration and BPM and choose the original or Archive stereo score.
license: Apache-2.0
---

# Density Launch Film

[Apache 2.0 license](runtime/LICENSE) · [Copyright and scope](runtime/NOTICE)

In a clone of Density Launch Film, run the commands from the repository root. For a standalone installation, run them from the `runtime/` directory beside this file. Keep the film's workspace outside the installed runtime and quote paths that contain spaces. [Production guide](runtime/DIRECTOR.md)

- **Try the skill.** For a demo or installation check, run the 15-second sample with the bundled JPEGs. It renders and verifies in one command. [First run](runtime/DIRECTOR.md#first-run)
- **Write the storyboard.** Start from the film's own JSON or [the template](runtime/styles/blockbuster-promo-video/templates/study.json). Set `duration_sec` and `bpm` from the brief. The defaults are 60 seconds and 128 BPM. The Blockbuster preset reflows all five acts at 1280×720 and 30 fps. Shorten copy and reduce chapters for shorter films. [Storyboard fields](runtime/DIRECTOR.md#storyboard) · [Beat map](runtime/styles/blockbuster-promo-video/STYLE.md)
- **Select and credit the images.** Use the user's files or URLs for specified shots. For a new subject, verify on-screen claims, search for licensed images by shot, and open each candidate at the intended crop. Refine a query or select a verified source if the subject misses the shot. Keep approved JPEGs and their credits together. [Media preparation](runtime/DIRECTOR.md#prepare-media)
- **Preflight, render and review.** Check the actual storyboard, fonts and JPEGs before rendering. Save exports and review frames under the film's `renders/` directory. Use the original score or pass `--score archive` for the alternate arrangement. Verify the finished MP4, then check readability, the blackout-to-reveal transition and the last seconds of any photo montage on playback. [Render](runtime/DIRECTOR.md#render) · [Verify](runtime/DIRECTOR.md#verify)
