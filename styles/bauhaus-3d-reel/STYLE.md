# Bauhaus 3D Reel

Six procedural scenes at 1280×720. The starter plays them in order at 15 seconds, 132 BPM and 60 fps with synthesized stereo audio. Rendering uses the bundled Three.js library. [Default storyboard](templates/study.json) · [JSON schema](templates/reel.schema.json)

| Act | Default time | Treatment |
| --- | --- | --- |
| Type | 0–1.8 s | An accent pulse becomes stepped typography and the brand word. |
| Form | 1.8–5.4 s | A raymarched sphere, rounded cube, torus, octahedron and metaballs morph inside dashed orbits. |
| Grid | 5.4–9.2 s | Patterned tiles flip, extrude and cast shadows as the camera dives into the center. |
| Flow | 9.2–11.3 s | A curl-warped pigment shader reveals a word. |
| Light | 11.3–12.9 s | 24,000 seeded particles form ribbons and gather into the brand mark. |
| End | 12.9–15 s | An editorial end card fades into the opening pulse. |

Set `brand_word`, the three title words and optional HUD and end captions. Use `bpm` from 90 to 160 and `fps` of 30 or 60. Choose `bauhaus_classic` for bone, vermilion and blue, `industrial_red` for warmer paper and slate, or `cobalt_tech` for blue and cyan. Preview longer words and characters that depend on system font fallback.

## Direct your own sequence

- **Shots and beats.** Set `shots` to an ordered array of scenes. Use `beats` for whole or half-beat lengths, or `duration_sec` for seconds. Use `type`, `form`, `grid`, `flow`, `light` or `end`. The total must be 10–20 seconds. Omit the top-level `duration_sec` to use the sum. For the default scene order, omit `shots` and set `duration_sec` to scale the original sequence.
- **Cutting and motion.** The default `rhythm: "beat"` snaps cuts to half beats and aligns individual animation changes to quarter beats when there is room. The main score and shot accents share the cut times. `rhythm: "exact"` preserves requested cut times to the nearest frame. For a fast reel, alternate distinct shots and give the final logo just enough time to read. Check the cut on playback with audio and use 60 fps for fast motion when possible.
- **Logo and end title.** Set `logo_png` to a transparent local PNG path relative to the storyboard. The `light` shot gathers particles into the logo silhouette. The brand reveal selects `end_artwork: "motion-lockup"` for a grainy MOTION title with the second O drawn as a solid disc and a single expanding ring. The other end treatments are `kinetic-type` for a staggered brand word and `auto` for the supplied logo when present. [Brand reveal example](templates/brand-reveal.json) · [Motion reference](https://x.com/klarkxy/status/2128518135653486729)
- **Data.** Set `grid_values` to 2–12 nonnegative numbers in the order they should appear. A `grid` shot uses a shared scale up to the largest value and labels each column with its value. Use your caption to identify what the values represent. [Data recap example](templates/project-recap.json)
- **Ending.** Set `end_mode` to `hold` to finish on the last shot. The default `loop` blends the final shot into the first frame of your chosen sequence. Use `end` when the last shot should be a brand card.

## Render and review

Run from the repository root or the installed Skill's `runtime/`. Install FFmpeg with ffprobe, libx264 and AAC. Install the matching Chromium once. [Playwright browser setup](https://playwright.dev/python/docs/browsers)

```sh
uv run --no-project --python 3.12 --with-requirements requirements-bauhaus.txt python -m playwright install chromium
uv run --no-project --python 3.12 --with-requirements requirements-bauhaus.txt python tools/make_film.py --config styles/bauhaus-3d-reel/templates/study.json --output films/bauhaus-demo/renders/bauhaus-reel.mp4
```

For a custom film, copy the storyboard under `films/<slug>/`. Keep its schema link pointed at the bundled schema. With `--output` omitted, the pipeline writes the MP4 to `renders/` next to the storyboard. From a standalone install, use absolute paths in the film workspace.

Pass `--score groove` to use the version C arrangement. It keeps the original drums, adds short offbeat bass notes and rim hits, and pulls back a quarter beat before the final brand card. The accents follow the storyboard's BPM and actual cut frames. The same option works with the preview command below.

The export includes an MP4, one review JPEG per shot, `preview.html` and `score.wav`. Give each version its own output directory so its HTML and WAV stay together. Chromium exports frame by frame, so 60 fps export can take several minutes. Inspect the review images, play the export and inspect the final hold or loop. To recheck the media properties of an existing MP4, run `python tools/verify_render.py --config <storyboard> --video <mp4>` using Python, ffprobe and FFmpeg.

To generate just the offline preview and WAV, use the standard Python requirements.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/render_bauhaus_3d.py --config styles/bauhaus-3d-reel/templates/study.json --out films/bauhaus-demo/renders --preview-only
```

For software WebGL export on a machine without hardware acceleration, use the same command with the Bauhaus requirements and replace `--preview-only` with `--software-gl`.

To use a Bauhaus segment inside a Blockbuster film, place its rendered MP4 in that film's `media/` directory. Reference its filename stem as the media key and set `"format": "mp4"`. Set optional `start_sec` and `end_sec` to select a range. The Blockbuster soundtrack supplies the final audio. [Clip workflow](../../DIRECTOR.md#prepare-media)

The animation engine was adapted from the supplied `bauhaus-3d-reel-module.zip`. The bundled Three.js r128 library is MIT licensed. [Three.js license](templates/vendor/THREE-LICENSE)
