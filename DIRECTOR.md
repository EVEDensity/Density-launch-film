# Blockbuster Promo Video production

Keep the storyboard, source media, and generated files with the selected film. For a new film in this repository, use `films/<slug>/launch-film.json`, `films/<slug>/media/`, and `films/<slug>/renders/`. For a film outside this checkout, supply its absolute paths to the same library tools.

## Prepare the storyboard and media

Start from the [example storyboard](styles/blockbuster-promo-video/templates/example_spacex_config.json). The [style reference](styles/blockbuster-promo-video/STYLE.md) explains how the fields appear on screen.

| Fields | How the renderer uses them |
| --- | --- |
| `bpm`, `duration_sec`, `accent_rgb` | Tempo, output length, and the accent RGB triplet. The original uses 128 BPM and 60 seconds. |
| `opening_word`, `opening_sub`, `opening_tag` | Masked display word, subtitle, and small opening label. |
| `media[].key` | Local filename stem. For `"key": "archive"`, place `archive.jpg` in the media directory. The list order drives the opening and montage. |
| `slams[]` | One or more title cards with `text`, optional `sub`, `dark`, and `flash_media_index`. |
| `chapters[]` | One or more chapters with `media_index`, `title_en`, `title_zh`, and `path`, plus optional `telemetry` and `badge`. `path` is a displayed label. |
| `climax_stamps[]` | Short text strings cycled during the accelerating montage. If supplied, use at least one. |
| `outro` | `headline`, `brand`, and `path` for the sign-off. Omit `media_index` for the montage ending. Set it when the brief calls for a single image in the capsule. |

Media indices start at zero. Keep an index within the media list to make the storyboard's choice unambiguous. Use the film's local JPEGs when they are available. For a storyboard with `media[].source` and `media[].query`, the bundled [`fetch_media.py`](tools/fetch_media.py) accepts `--config` and `--out` to fetch candidate images. Check that the selected images match the captions and that their sources permit the intended use.

## Render

Use Python 3.10 or later, NumPy, Pillow 9.1 or later, and FFmpeg on `PATH`. The renderer looks up system display, monospace, and CJK fonts. Provide a supported CJK font for Chinese captions.

The example uses PowerShell. Set the two roots to the actual library checkout and film directories before running it. The roots can live outside each other, and the command can run from any working directory.

```powershell
$libraryRoot = 'C:/path/to/Density-launch-film'
$filmRoot = 'C:/path/to/films/my-launch'
$storyboard = Join-Path $filmRoot 'launch-film.json'
$mediaDir = Join-Path $filmRoot 'media'
$renders = Join-Path $filmRoot 'renders'
$video = Join-Path $renders 'launch-v01.mp4'
New-Item -ItemType Directory -Force -Path $renders | Out-Null

uv run --no-project --python 3.12 --with numpy --with 'pillow>=9.1' python (Join-Path $libraryRoot 'core/render/render_blockbuster.py') --config $storyboard --media $mediaDir --output $video
```

Choose a fresh filename for a new iteration. The renderer's FFmpeg command overwrites an existing file at `--output`.

### Choose a score

| Option | Soundtrack |
| --- | --- |
| Omit `--score`, or pass `--score original` | The original 128 BPM trailer score with kick, arpeggio, accelerating snare roll, and sustained chord at the reveal. |
| `--score archive` | The Reel 01 alternate score with synthesized tape clicks and a four-note motif. Percussion varies between chapters, the break lands before the reveal, and the motif returns in the finale. The renderer aligns the title and chapter cues to the storyboard's beat grid and applies loudness normalization to this score. |

To compare the soundtracks, use the same storyboard and media for both renders and give the Archive render a separate filename.

```powershell
$archiveVideo = Join-Path $renders 'launch-v01-archive.mp4'
uv run --no-project --python 3.12 --with numpy --with 'pillow>=9.1' python (Join-Path $libraryRoot 'core/render/render_blockbuster.py') --config $storyboard --media $mediaDir --score archive --output $archiveVideo
```

## Verify

Use the same path variables from above and set `$video` to the existing export. The verifier requires Python 3.10 or later and `ffprobe` on `PATH`. Frame export also requires `ffmpeg`. The verifier uses the Python standard library.

```powershell
uv run --no-project --python 3.12 python (Join-Path $libraryRoot 'tools/verify_render.py') --config $storyboard --media $mediaDir --video $video --frames-dir (Join-Path $renders 'review-v01')
```

The JSON report goes to stdout. It checks that storyboard JPEGs are present and non-empty, the video is 1280 × 720 at 30 fps, the duration matches the storyboard within one frame, and the MP4 has stereo audio. Expect exit code `0` for a pass and `1` for a failed check. With `--frames-dir`, the script exports one midpoint JPEG for each act present after the checks pass. Repeat exports for the same video name refresh those JPEGs. For a montage ending, also watch the capsule after the title appears and confirm that distinct images keep rotating through the final seconds. The midpoint JPEG alone captures only one image from that sequence.
