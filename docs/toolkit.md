# Blockbuster Promo Video Skill (`blockbuster-promo-video`)

> 用 AI 一句话 + 纯代码，自动抓取真实影像、合成 128 BPM 电影预告片配乐，一键渲染「瑞士极简排版 × 强节奏卡点」大片。

An open-source AI Agent Skill & standalone Python/Remotion toolkit for generating high-energy, 128 BPM beat-synced promotional films, tech launch trailers, and annual recaps — zero manual NLE editing required.

## Features

- **Letter-Mask Opening**: Oversized display typography on warm ivory (`#F4F3EE`) masking half-beat rapid-fire footage, zooming seamlessly through the letterforms.
- **Kinetic Word Slams**: High-contrast ivory/obsidian beat-locked typography bursts.
- **Cinema-Graded Chapters + Live Telemetry HUD**: Color grading, letterbox bars, opening flashes and zoom, optional chapter badges, and live monospace path and telemetry readouts.
- **Accelerating Strobe Climax + 0.2s Vacuum Drop**: Double-time to quad-time montage synced to an accelerating snare roll, cutting to 0.2s silence before the finale impact.
- **Ending Capsule Video Window**: Smooth collapse into a centered rounded pill video window on warm ivory.
- **Built-in 128 BPM Trailer Score**: Procedural stereo soundtrack with sub-bass Braaam, punchy kick/snare/16th-hats, synth arpeggio, snare roll riser, and triumphant finale chord.

## Installation

From a checkout, open an Agent at the repository root and request the `blockbuster-promo-video` Skill. The [project instructions](../AGENTS.md) point to its entry.

With Claude Code, install the plugin from the repository marketplace:

```sh
claude plugin marketplace add EVEDensity/Density-launch-film
claude plugin install blockbuster-promo-video@density-film
```

For an agent with a skills directory, copy [plugin/skills/blockbuster-promo-video/](../plugin/skills/blockbuster-promo-video/) into it. The installed entry uses a separate library checkout for the renderer and style. Clone the library into `~/Density-launch-film`, or set `DENSITY_FILM_ROOT` to the absolute path of an existing checkout. You can keep your film in any working directory.

## SpaceX example

Run these commands from the library root with Python 3.10+, NumPy, Pillow 9.1+, FFmpeg and ffprobe available. The example JSON contains search terms for candidate images. Review the fetched sources and the claims in the example before rendering.

```sh
mkdir -p films/spacex/renders
config=styles/blockbuster-promo-video/templates/example_spacex_config.json
python3 tools/fetch_media.py --config "$config" --out films/spacex/media
python3 core/render/render_blockbuster.py --config "$config" --media films/spacex/media --output films/spacex/renders/promo.mp4
python3 tools/verify_render.py --config "$config" --media films/spacex/media --video films/spacex/renders/promo.mp4
```

For an offline example using the included photos, see the [Density quick start](../README.md). See the [production workflow](../DIRECTOR.md) for PowerShell commands and the [score choices](../DIRECTOR.md#choose-a-score) for an Archive comparison.
