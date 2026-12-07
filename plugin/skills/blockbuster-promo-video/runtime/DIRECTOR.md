# Density production workflow

The supported preset is one 128-beat film: 60 seconds, 128 BPM, 1280×720 landscape, 30 fps and stereo audio. The renderer checks declared `duration_sec`, `bpm`, `width`, `height` and `fps` before encoding. Different runtimes, vertical layouts and 1080p need a separately authored preset. Both scores follow the same five-act timeline.

## Storyboard

Copy [study.json](styles/blockbuster-promo-video/templates/study.json) into a film workspace. Its [two abstract JPEGs](styles/blockbuster-promo-video/templates/media/) form a complete offline example. Follow the [style guide](styles/blockbuster-promo-video/STYLE.md) for timing. Edit the opening word, cards, chapters, accent and sign-off together. Media keys are unique filename stems. Each chapter’s `media_index` counts from zero. Omit `outro.media_index` for the cycling capsule, or set it to hold a specific photo. Check factual claims against their sources.

## Prepare media

Use one decodable `<key>.jpg` per media entry. To inspect alternative imagery, run the following from the library root and choose a new or empty destination:

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/fetch_media.py --config styles/blockbuster-promo-video/templates/study.json --out candidate-media
```

- `source: "wiki"` and `query` search Commons for a credited landscape JPEG with machine-readable CC BY, CC BY-SA, CC0 or public-domain mark terms. The results can change. Review the source page, subject, credit and applicable terms before including the image.
- With a verified HTTPS `source_url`, supply `credit.author`, `credit.license` and `credit.license_url` on the item, or common defaults in the storyboard’s `source_credit`. For NASA or another collection, check the specific file’s credit and terms. A collection name alone cannot establish reuse rights.
- Add `source_second` to extract a frame from a direct MP4. GitHub blob links are resolved to raw content. A source reused by several entries downloads once. Extracted frames retain the upstream framing; use a film’s included JPEGs to match its exact crops and grading.
- Success produces JPEGs and `credits.json` together. Include the required credits and terms when distributing an adaptation. A failed lookup or decode exits with an error and leaves the destination untouched.

## Render

Install Python 3.10+ and FFmpeg with libx264, AAC and ffprobe. Commands below use uv and the supplied requirements file. Alternatively, install `python -m pip install -r requirements.txt` in a virtual environment and run the same scripts with its Python interpreter. On Linux use DejaVu and Noto CJK (e.g. Debian/Ubuntu packages `fonts-dejavu-core` and `fonts-noto-cjk`). Windows and macOS use installed system fonts. Override any role with `--font-display` (also `--font`), `--font-mono` or `--font-cjk` plus the path to a TTF, OTF or TTC. Each selected font must contain the characters drawn with it.

Run from the library root, or the installed Skill’s `runtime/` directory. Use an absolute `--output` inside your film workspace when running from the installed Skill:

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python core/render/render_blockbuster.py --config styles/blockbuster-promo-video/templates/study.json --media styles/blockbuster-promo-video/templates/media --output /path/to/my-film/renders/study.mp4
```

The renderer creates the output directory. Missing or invalid inputs stop the render. A successful rerender replaces the specified output.

### Choose a score

The default `original` arrangement has a kick, arpeggio and snare build. Pass `--score archive` for tape clicks and the four-note Reel 01 theme. Use a distinct output path for the alternate mix.

## Verify

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/verify_render.py --config styles/blockbuster-promo-video/templates/study.json --media styles/blockbuster-promo-video/templates/media --video /path/to/my-film/renders/study.mp4 --frames-dir /path/to/my-film/renders/review
```

A successful JSON report includes the duration, frame rate, dimensions and stereo channel count. Exit code 1 indicates a failed check. The optional frame directory receives one sample per act. For a cycling capsule, also watch the final seconds after the headline settles.
