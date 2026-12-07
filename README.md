https://github.com/user-attachments/assets/edd64154-875a-46ec-8604-bb37e52c9020

<h1 align="center">Density Launch Film</h1>

<p align="center"><a href="README.zh-CN.md">简体中文</a></p>

<p align="center"><strong>Turn photos and short clips into a five-act film cut to the beat.</strong></p>

<p align="center">Density Launch Film is an agent skill for Claude Code, Cursor, and Codex. Give it JPEGs, short MP4s, and a JSON storyboard to render a launch film, teaser, or year-in-review reel. Set the duration and BPM, then choose the Original or Archive score.</p>

<p align="center">⭐ If you like Density Launch Film, a star on GitHub helps others find it.</p>

[![Five frames from the 2026 demo, showing the letter mask, title impact, telemetry chapter, strobe montage, and capsule finale](docs/demo/five-act-preview.jpg)](https://github.com/EVEDensity/Density-launch-film/releases/download/v2.1.0/2026_year_in_review_blockbuster.mp4)

Letter mask → Title impacts → Telemetry chapters → Strobe cuts → Capsule finale. [Download the 2026 demo](https://github.com/EVEDensity/Density-launch-film/releases/download/v2.1.0/2026_year_in_review_blockbuster.mp4)

## Install

Run the command for your agent from your project directory with Node.js 22.20+.

**Claude Code**

```sh
npx -y skills add https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip -a claude-code -y --copy
```

**Cursor**

```sh
npx -y skills add https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip -a cursor -y --copy
```

**Codex**

```sh
npx -y skills add https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip -a codex -y --copy
```

Start a new agent session and ask “Use Density Launch Film to render and verify the bundled 15-second sample.” Rerun the install command to update the skill. [Download the skill ZIP](https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip) · [Other installation methods](docs/toolkit.md#安装-skill)

## Render the sample

Install uv and an FFmpeg build with ffprobe, libx264 and AAC. From the checkout, run the command below. From an installed skill, run it inside `runtime/` and point `--out` at an absolute path in your workspace. [Setup by operating system](DIRECTOR.md#first-run)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/smoke_test.py --out films/smoke-test/renders
```

The check writes a 15-second MP4 and five review frames. Add `--score archive` to hear the tape clicks and four-note theme.

## Make a film

Copy the storyboard template to `films/my-film/launch-film.json`. The preset defaults to 60 seconds and 128 BPM and exports at 1280×720, 30 fps. Adjust `duration_sec`, `bpm`, and the act titles for your brief. [Storyboard template](styles/blockbuster-promo-video/templates/study.json) · [Five-act beat map](styles/blockbuster-promo-video/STYLE.md)

MP4 clips require version 2.2.0 or later. Put `ridge.jpg` and `motion.mp4` in the film's `media/` directory for this example. Chapters select either one by zero-based `media_index`.

```json
{
  "media": [
    { "key": "ridge" },
    { "key": "motion", "format": "mp4", "start_sec": 0.5, "end_sec": 4.5 }
  ]
}
```

MP4 clips play at their original speed and hold their last frame when a shot runs longer. The score supplies the exported audio. Keep selected assets and source credits with the storyboard. [Media preparation and trim rules](DIRECTOR.md#prepare-media)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/make_film.py --config films/my-film/launch-film.json
```

The command preflights the inputs, renders the film, and writes the export and review frames to `renders/`. [Production guide](DIRECTOR.md) · [Example films](styleboard/README.md) · [Release process](docs/toolkit.md#维护与发布)

The toolkit and practice assets are Apache 2.0. Film-specific media follows its source terms. [License](LICENSE) · [Media credits](LICENSES/media.md)
