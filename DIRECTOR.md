# Density-video production guide

Choose **Bauhaus 3D Reel** for procedural graphics at 30 or 60 fps. Set `"style": "bauhaus-3d-reel"` and use `tools/make_film.py` with the browser dependencies. Choose the sequence, logo or data and ending in the Bauhaus storyboard. [Bauhaus workflow](styles/bauhaus-3d-reel/STYLE.md)

The Blockbuster preset renders five acts at 1280×720, 30 fps with stereo sound. Set `duration_sec` and `bpm` independently. The blackout, musical drop and full capsule reveal share the same clock in both score presets. [Five-act beat map](styles/blockbuster-promo-video/STYLE.md)

## First run

Run the commands from the repository root or from the standalone Skill's `runtime/`. Install uv and an FFmpeg build with ffprobe, libx264 and AAC. Make them available on PATH in the terminal the Agent uses. [uv installation](https://docs.astral.sh/uv/getting-started/installation/) · [FFmpeg downloads](https://ffmpeg.org/download.html)

| System | Example setup |
| --- | --- |
| Windows | `winget install --id astral-sh.uv -e`, then `winget install --id Gyan.FFmpeg -e`. Open a new terminal to pick up PATH changes. |
| macOS | `brew install uv ffmpeg-full`. Add the keg's executable folder with `export PATH="$(brew --prefix ffmpeg-full)/bin:$PATH"`. [Homebrew formula](https://formulae.brew.sh/formula/ffmpeg-full) |
| Debian / Ubuntu | Install uv via its guide above. Run `sudo apt install ffmpeg fonts-dejavu-core fonts-noto-cjk` for FFmpeg and fonts. |

Use the bundled JPEGs for a 15-second installation check. Set `--out` to an absolute path in your film workspace when running from an installed Skill. Quote paths containing spaces.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/smoke_test.py --out films/smoke-test/renders
```

It checks the environment and JPEGs, then outputs `density-smoke-original.mp4`, five JPEGs in `review/` and a JSON verification report in the terminal. Add `--score archive` to test the other mix. The first uv run can download Python or its packages. The bundled-assets sample, local renders and verification work offline once those dependencies are available.

With a Python 3.10+ virtual environment, run `python -m pip install -r requirements.txt` and use its Python interpreter in place of the uv prefix. For example, run `python tools/smoke_test.py --out films/smoke-test/renders` in that environment.

## Storyboard

Copy the template into a film directory such as `films/my-film/`, then edit it for your brief. Use the bundled JPEGs for a demo. Name prepared files `<key>.jpg` or `<key>.mp4` and keep the storyboard's media order for index-based shots and the finale. [Storyboard template](styles/blockbuster-promo-video/templates/study.json) · [Practice assets](styles/blockbuster-promo-video/templates/media/)

The template's `$schema` enables field completion and structural checks in compatible editors. For offline editing, point it to the bundled schema using a path relative to the storyboard. Preflight validates cross-field rules such as index bounds and duplicate media keys. [JSON Schema](styles/blockbuster-promo-video/templates/storyboard.schema.json)

| Fields | Values |
| --- | --- |
| `duration_sec`, `bpm` | Positive numbers. Defaults are 60 seconds and 128 BPM. The five acts scale with duration and snap to the beat grid where possible. Use short copy and fewer chapters at shorter durations. |
| `width`, `height`, `fps` | Optional. The values for this preset are 1280, 720 and 30. |
| `opening_word`, `opening_sub`, `opening_tag` | Strings for the image mask, subtitle and small label. |
| `media` | One or more JPEG or MP4 entries. Each has a filename-safe `key`, unique without regard to case. Set `format` to `"mp4"` for a prepared clip. When `format` is omitted, an `.mp4` `local_file` selects MP4 and other entries default to JPEG. |
| `slams` | One or more title cards with string `text`. Optional fields are string `sub`, boolean `dark` and `flash_media_index`. |
| `chapters` | One or more chapters with `media_index` and strings `title_en`, `title_zh`. Optional `telemetry` and `badge` are strings. |
| `accent_rgb`, `climax_stamps` | Optional. Accent is three integers from 0 to 255. Stamps are a non-empty array of strings. |
| `outro` | Strings `headline`, `brand`. Set `media_index` to keep a specific asset in the capsule. Omit it or use `null` to cycle through `media`. |

All media indices are zero-based integers smaller than the number of media entries. Omit `flash_media_index` or use `null` for a title card without a media flash.

## Prepare media

For a new film, verify factual captions against primary sources and source each shot. Prepare candidates in a new directory in the film workspace. Review each asset at the intended crop and check its subject, source and license. Keep the chosen JPEGs, MP4s and credits together in the film's `media/` directory.

The commands below use `films/my-film/` as the workspace. From an installed Skill, replace it with your film's absolute path.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/fetch_media.py --config films/my-film/launch-film.json --out films/my-film/candidate-media
```

- `query` searches Wikimedia Commons by default. It finds a landscape JPEG with machine-readable CC BY, CC BY-SA, CC0 or public-domain mark terms. Refine the query or select a specific source when the result misses the shot. Review the source page for any attribution and adaptation terms.
- `local_file` supplies a JPEG or MP4 and takes precedence over a query. Its path can be absolute or relative to the storyboard. Use `--media` to render an entire directory of prepared assets.
- `source_url` supplies a verified HTTPS image or MP4. Set `format` to `"mp4"` to keep a direct video source as a clip. Set `credit.author`, `credit.license` and `credit.license_url` per entry or provide common defaults in `source_credit`. Review the asset's reuse terms.
- `source_second` extracts a JPEG still from a direct MP4. Keep the entry in JPEG format for this workflow. Multiple entries from the same URL share the download.

The fetcher writes the assets and `credits.json` together after successful lookup and decoding. Keep the corresponding credit records if you select a subset.

### Trim and place MP4 clips

Set optional `start_sec` and `end_sec` in source seconds. Playback starts at zero by default and runs up to the exclusive end or the end of the file, whichever comes first. The selected range must contain a decodable video frame.

```json
{ "key": "motion", "format": "mp4", "start_sec": 0.5, "end_sec": 4.5 }
```

This entry reads `media/motion.mp4`. Use its index anywhere the storyboard selects an asset, including chapters, title flashes and the capsule. Clips start from the chosen in-point on every cut. They play at normal speed, crop to the 16:9 canvas and follow the preset camera and grade. A beat cut can end the shot early. A longer shot holds the last frame of the clip. The selected score supplies the full stereo soundtrack.

## Render

One command preflights the storyboard, fonts and prepared assets, encodes the MP4 and verifies the result. For an installed Skill, pass the absolute path to the storyboard in your film workspace.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/make_film.py --config films/my-film/launch-film.json
```

By default the command reads JPEGs and MP4s from `media/` beside the storyboard. It writes the export to `renders/` and one frame per act to `renders/review/`. Use `--media` or `--output` to select other paths. An explicit output path ending in `.mp4` places the review folder beside that MP4.

To run the stages separately, use these commands and the verification command below. Use the same font overrides in preflight and render.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/check_environment.py --config films/my-film/launch-film.json --media films/my-film/media
uv run --no-project --python 3.12 --with-requirements requirements.txt python core/render/render_blockbuster.py --config films/my-film/launch-film.json --media films/my-film/media --output films/my-film/renders/launch-film.mp4
```

The renderer checks the storyboard before fetching media or encoding. Omit `--media` to let it prepare candidates from the storyboard when making a first draft. It prints the resulting media directory beside the MP4. Use that directory for verification or rerenders. Each export can use its own filename. A successful rerender replaces the specified output.

The font arguments are `--font-display` for the mask, headlines and stamps, `--font-mono` for labels, and `--font-cjk` for captions and the signature. Use a TTF, OTF or TTC file covering all text for that role. For Chinese headlines or labels, use the corresponding display or mono override if the system choice lacks those characters.

### Choose a score

The default `original` arrangement has a kick, arpeggio and snare build. Pass `--score archive` for tape clicks and the four-note Reel 01 theme. The one-command workflow adds `-archive` to the default filename for that score.

## Verify

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/verify_render.py --config films/my-film/launch-film.json --media films/my-film/media --video films/my-film/renders/launch-film.mp4 --frames-dir films/my-film/renders/review
```

Check `"ok": true` in the JSON report. It includes the expected and observed video duration, frame rate, dimensions and audio properties. The optional review directory receives one JPEG per act. A failed check exits with code 1.

Play the file at normal speed. Check the subject against each caption, read the full title and subtitle before the next cut, and listen across the blackout and reveal. Inspect clip motion and trim points. Watch a cycling capsule through the last frame with the headline in view. Keep the selected assets and credit manifest with the film.
