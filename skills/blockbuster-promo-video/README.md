# Blockbuster Promo Video Skill (`blockbuster-promo-video`)

> 用 AI 一句话 + 纯代码，自动抓取真实影像、合成 128 BPM 电影预告片配乐，一键渲染「瑞士极简排版 × 强节奏卡点」大片。

An open-source AI Agent Skill & standalone Python/Remotion toolkit for generating high-energy, 128 BPM beat-synced promotional films, tech launch trailers, and annual recaps — zero manual NLE editing required.

## Features

- **Letter-Mask Opening**: Oversized display typography on warm ivory (`#F4F3EE`) masking half-beat rapid-fire footage, zooming seamlessly through the letterforms.
- **Kinetic Word Slams**: High-contrast ivory/obsidian beat-locked typography bursts.
- **Cinema-Graded Chapters + Live Telemetry HUD**: Automated teal-orange/aerospace LUT, 2.35:1 cinema letterbox bars, beat-0 flash + zoom-punch, mid-chapter accent badges, and live monospace path/telemetry readouts.
- **Accelerating Strobe Climax + 0.2s Vacuum Drop**: Double-time to quad-time montage synced to an accelerating snare roll, cutting to 0.2s silence before the finale impact.
- **Ending Capsule Video Window**: Smooth collapse into a centered rounded pill video window on warm ivory.
- **Built-in 128 BPM Trailer Score**: Procedural stereo soundtrack with sub-bass Braaam, punchy kick/snare/16th-hats, synth arpeggio, snare roll riser, and triumphant finale chord.

## Directory Structure

```text
blockbuster-promo-video/
├── SKILL.md                          # AI Agent Skill instructions (Claude / Gemini / Cursor)
├── README.md                         # Documentation
├── LICENSE                           # MIT License
├── scripts/
│   ├── fetch_media.py                # Fetch high-res public photos (NASA API / Wikimedia Commons)
│   └── render_blockbuster.py         # JSON-driven 128 BPM video + audio renderer (Python + FFmpeg)
└── templates/
    ├── example_spacex_config.json    # Ready-to-run SpaceX 2026 storyboard config
    └── RemotionPromoSkeleton.tsx     # Optional 1080p Remotion (React/TS) composition skeleton
```

## Quick Start

Run these commands from the `skills/blockbuster-promo-video/` directory. For the Density film's existing storyboard and assets, see the [project README](../../README.md).

```bash
pip install numpy pillow
# Ensure ffmpeg is installed (brew install ffmpeg / apt install ffmpeg)

# 1. Fetch public high-res NASA/Wikimedia imagery for the example config
python3 scripts/fetch_media.py --config templates/example_spacex_config.json --out ./media_spacex

# 2. Render the 60s 128 BPM blockbuster MP4
python3 scripts/render_blockbuster.py \
  --config templates/example_spacex_config.json \
  --media ./media_spacex \
  --output spacex_blockbuster_60s.mp4
```

## Use as an AI Agent Skill

Copy this folder (or `SKILL.md` + `scripts/` + `templates/`) into your agent's skills directory (e.g., `.claude/skills/blockbuster-promo-video` or your Gemini Skills Manager), then prompt:

> "Use `blockbuster-promo-video` to create a 60-second 128 BPM blockbuster promo video for [your topic/brand/year]."

## License

MIT
