---
name: blockbuster-promo-video
description: Create high-energy, 128 BPM beat-synced blockbuster promotional videos and year-in-review films combining Swiss minimalist editorial typography (letter-mask opening, kinetic word slams, monospace telemetry HUD, capsule video window outro) with real public photography or AI video clips. Use whenever the user asks to design, storyboard, script, or render a high-impact launch film, brand promo, SpaceX/tech showcase, or annual recap video.
---

# Blockbuster Promo Video (`blockbuster-promo-video`)

End-to-end production workflow and executable renderer for 50–60s, 128 BPM beat-locked editorial blockbuster films (inspired by minimalist tech IPO launch films and high-contrast aerospace/brand trailers).

## Core Creative Rules

1. **Substance First (Real Imagery Over Abstract Fillers)**: Anchor every chapter in recognizable, high-contrast photography or AI-generated realistic footage. Never stretch abstract shaders across a full film.
2. **128 BPM Beat-Locked Pacing (`0.46875s / beat`)**:
   - **Act 1 (0–7s, Beats 0–15) — Letter-Mask Opening**: Massive display word (`2026`, `STARSHIP`, brand name) on warm ivory (`#F4F3EE`) filled with half-beat (`0.23s`) rapid photo flashes, ending with an exponential zoom-through.
   - **Act 2 (7–14s, Beats 15–30) — Kinetic Word Slams**: Alternating obsidian (`#090B0E`) and ivory (`#F4F3EE`) impact cards, 1–3 words per beat with scale-punch (`1.16x -> 1.0x`) and 0.25s footage flashes.
   - **Act 3 (14–38s, Beats 30–81) — Milestone Chapters**: 2.8–4.0s per chapter with 2-frame high-energy flash-cut, kick-synced zoom-punch (`1.22x -> 1.04x`), mid-chapter secondary push-in + accent badge, cinema letterbox bars, and live-updating monospace telemetry/path HUD.
   - **Act 4 (38–48s, Beats 81–102) — Accelerating Strobe Climax**: Double-time to quad-time rapid montage (`0.23s -> 0.12s`) synced to an accelerating snare roll (8th -> 16th -> 32nd notes), ending in a **0.20s hard vacuum silence blackout**.
   - **Act 5 (48–60s, Beats 102–128) — Capsule Video Window Finale**: Sub-bass drop snaps the footage into a centered rounded pill/capsule window (`590x182`, `radius=91`) on warm ivory (`#F4F3EE`) with headline above and signature + closing monospace path below.

## Workflow

1. **Research & Fact-Check Milestones**: For real-world recaps or company films (e.g., SpaceX, Year in Review), verify exact dates, numbers, and milestones first.
2. **Generate Storyboard JSON**: Create a JSON config matching `templates/example_spacex_config.json` with `opening_word`, `slams`, `chapters`, `climax_stamps`, and `outro`.
3. **Fetch Public High-Res Media**: Run `scripts/fetch_media.py --config <your_config.json> --out <media_dir>` from the skill directory, or point the renderer at a directory containing your own `<key>.jpg` photos.
4. **Render Finished MP4**: Run `scripts/render_blockbuster.py --config <your_config.json> --media <media_dir> --output <output.mp4>` from the skill directory to synthesize the 128 BPM trailer score and render the beat-locked H.264 + AAC video via `ffmpeg`.
5. **Optional Remotion Upgrade**: For 4K React/WebGL motion graphics or swapping in AI-generated MP4 clips (Kling / Veo / Seedance), drop `templates/RemotionPromoSkeleton.tsx` into a Remotion project.

## Requirements

- Python 3.9+ (`numpy`, `pillow`)
- `ffmpeg` on `PATH`
- System sans/mono/CJK fonts (Inter / Noto Sans CJK / Noto Sans Mono, configurable in JSON)
