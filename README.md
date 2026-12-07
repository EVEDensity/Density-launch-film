<h1 align="center">Density-video</h1>

<p align="center"><strong><a href="styleboard/README.md">Browse the cases and choose a starting point →</a></strong></p>

Pick a photo montage with a rotating capsule finale or a geometric logo reveal. Give the case ID to your agent, or compare a short local excerpt first. The brand reveal has two scores you can audition over the same picture.

<p align="center"><a href="README.zh-CN.md">简体中文</a></p>

<p align="center"><strong>Choose a case, preview it locally, then render the storyboard and score you selected.</strong></p>

<p align="center">Density-video is an agent skill and CLI for editing photos and short clips into Blockbuster films or directing procedural Bauhaus 3D reels.</p>

<p align="center">⭐ If you like Density-video, a star on GitHub helps others find it.</p>

![Five frames from the 2026 demo, showing the letter mask, title impact, telemetry chapter, strobe montage, and capsule finale](docs/demo/five-act-preview.jpg)

[Watch the year-in-review demo](https://github.com/user-attachments/assets/edd64154-875a-46ec-8604-bb37e52c9020)

<p align="center">Letter mask → Title impacts → Telemetry chapters → Strobe cuts → Capsule finale.</p>

<h2 align="center" id="install">Install</h2>

[Download the v3.0.2 standalone skill](https://github.com/EVEDensity/Density-video/releases/download/v3.0.2/density-video-v3.0.2.zip) · [Client setup and runtime requirements](docs/toolkit.md)

After installation, try “Show me the two brand-reveal scores over the same picture. Wait for my choice before rendering the film.”

Clone the repository and open its root in your agent.

```sh
git clone --depth 1 https://github.com/EVEDensity/Density-video.git
cd Density-video
```

Start a new agent session and ask “Use Density-video to render and verify the bundled 15-second sample.” For use in another workspace, build a standalone ZIP from the checkout. [Installation and upgrade guide](docs/toolkit.md#安装-skill)

<h2 align="center" id="render-the-sample">Render the sample</h2>

Install uv and an FFmpeg build with ffprobe, libx264 and AAC. From the checkout, run the command below. From an installed skill, run it inside `runtime/` and point `--out` at an absolute path in your workspace. [Setup by operating system](DIRECTOR.md#first-run)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/smoke_test.py --out films/smoke-test/renders
```

The check writes a 15-second MP4 and five review frames. Add `--score archive` to hear the tape clicks and four-note theme.

<h2 align="center" id="make-a-film">Make a film</h2>

Choose Blockbuster for photos and clips, or Bauhaus for a custom sequence with typography, logo particles and data grids. [Bauhaus workflow](styles/bauhaus-3d-reel/STYLE.md)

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
