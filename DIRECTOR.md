# Density production workflow

The default is 60 seconds at 128 BPM, landscape 1280×720, 30 fps and stereo. Set `duration_sec` and `bpm` independently. The library distributes the five acts across the requested duration and snaps their boundaries to the new beat grid where possible. The blackout, musical drop and full capsule reveal share the same clock in both score presets.

## First run

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and an [FFmpeg distribution](https://ffmpeg.org/download.html) with ffprobe, libx264 and AAC. Put the executables on PATH. From the repository root or the installed Skill’s `runtime/`, run this with the actual storyboard; the template below is an English smoke test. A Chinese film needs a font covering its Chinese text. Use the same font overrides for preflight and render.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/check_environment.py --config styles/blockbuster-promo-video/templates/study.json
```

The check loads the storyboard, checks required packages, encoders and ffprobe, selects the three font files, and reports the five act-start frames. First-time dependency installation and web search need network access. After installing dependencies and choosing the JPEGs, rendering and verification work offline.

## Storyboard

Copy [study.json](styles/blockbuster-promo-video/templates/study.json) into a film workspace. Its [two abstract JPEGs](styles/blockbuster-promo-video/templates/media/) form a complete offline example. Follow the [style guide](styles/blockbuster-promo-video/STYLE.md) for timing. Edit the opening word, cards, chapters, accent and sign-off together. Media keys are unique filename stems. Each chapter’s `media_index` counts from zero. Omit `outro.media_index` for the cycling capsule, or set it to hold a specific photo. Check factual claims against their sources.

## Prepare media

For a new film, search the web for primary sources for factual captions and use specific Commons image queries for the shots. Prepare the candidates in a fresh directory in the film workspace. Open each JPEG at the intended crop, compare its subject to the caption, and inspect credits.json. If an image is off-topic, refine its query and fetch into a new directory. The commands below assume you saved your storyboard as /path/to/my-film/launch-film.json. Substitute your own film directory throughout.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/fetch_media.py --config /path/to/my-film/launch-film.json --out /path/to/my-film/candidate-media
```

- A `query` searches Commons by default (explicit `source: "wiki"` also works) for a credited landscape JPEG with machine-readable CC BY, CC BY-SA, CC0 or public-domain mark terms. The results can change. Review the source page, subject, credit and applicable terms before including the image.
- For an assigned image use `local_file` (a JPEG relative to the JSON, or an absolute path). It takes precedence over a query and is copied exactly. Pass `--media` to render an entire explicitly selected directory without network requests.
- With a verified HTTPS `source_url`, supply `credit.author`, `credit.license` and `credit.license_url` on the item, or common defaults in the storyboard’s `source_credit`. For NASA or another collection, check the specific file’s credit and terms. A collection name alone cannot establish reuse rights.
- Add `source_second` to extract a frame from a direct MP4. GitHub blob links are resolved to raw content. A source reused by several entries downloads once. Extracted frames retain the upstream framing; use a film’s included JPEGs to match its exact crops and grading.
- Success produces JPEGs and `credits.json` together. Include the required credits and terms when distributing an adaptation. A failed lookup or decode exits with an error and leaves the destination untouched.

## Render

Install Python 3.10+ and FFmpeg with libx264, AAC and ffprobe. Commands below use uv and the supplied requirements file. Alternatively, install `python -m pip install -r requirements.txt` in a virtual environment and run the same scripts with its Python interpreter. On Linux use DejaVu and Noto CJK (e.g. Debian/Ubuntu packages `fonts-dejavu-core` and `fonts-noto-cjk`). Windows and macOS use installed system fonts. Override any role with `--font-display` (also `--font`), `--font-mono` or `--font-cjk` plus the path to a TTF, OTF or TTC. Each selected font must contain the characters drawn with it.

Run from the library root, or the installed Skill’s `runtime/` directory. Use an absolute `--output` inside your film workspace when running from the installed Skill:

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python core/render/render_blockbuster.py --config /path/to/my-film/launch-film.json --media /path/to/my-film/candidate-media --output /path/to/my-film/renders/study.mp4
```

For a first draft, omit `--media` to fetch the storyboard’s queries and explicit sources automatically. The renderer prints the selected directory and writes it alongside the MP4 with credits.json. Pass that exact directory to verification and subsequent renders. For an offline smoke test, use the bundled study.json as the config and its sibling media directory as --media. The renderer creates the output directory. Missing or invalid inputs stop the render. A successful rerender replaces the specified output.

### Choose a score

The default `original` arrangement has a kick, arpeggio and snare build. Pass `--score archive` for tape clicks and the four-note Reel 01 theme. Use a distinct output path for the alternate mix.

## Verify

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/verify_render.py --config /path/to/my-film/launch-film.json --media /path/to/my-film/candidate-media --video /path/to/my-film/renders/study.mp4 --frames-dir /path/to/my-film/renders/review
```

A successful JSON report includes the duration, frame rate, dimensions and stereo channel count. Exit code 1 indicates a failed check. The optional frame directory receives one sample per act. For a cycling capsule, also watch the final seconds after the headline settles.

### Final review

Run the verifier on the delivered MP4 and sample every act. It compares video and audio duration against the storyboard and reports the frame-aligned act starts. For editorial review, play the file at normal speed: check the actual subject against the chapter, read the full title and subtitle before the next cut, listen across the blackout and reveal, and watch the capsule through the last frame. A passing technical report alone cannot establish relevance or readability. Keep the selected images and attribution manifest with the local film.
