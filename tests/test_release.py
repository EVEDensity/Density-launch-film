from argparse import Namespace
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugin/skills/blockbuster-promo-video"
sys.path.insert(0, str(ROOT / "tools"))
import fetch_media
from storyboard import Timeline, media_keys


def run(*args, cwd=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True)


class DistributionTests(unittest.TestCase):
    def test_package_matches_sources_and_marketplace(self):
        result = run(ROOT / "tools/package_skill.py", "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"][0]
        self.assertEqual((ROOT / market["source"] / "skills" / market["name"]).resolve(), SKILL)

    def test_installed_skill_runs_without_a_checkout(self):
        with tempfile.TemporaryDirectory() as temp:
            copy = Path(temp) / "installed"
            shutil.copytree(SKILL, copy)
            with patch.dict("os.environ", {"DENSITY_FILM_ROOT": ""}):
                result = run(copy / "scripts/locate_project.py", cwd=temp)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(Path(result.stdout.strip()).samefile(copy / "runtime"))
            for script in ("core/render/render_blockbuster.py", "tools/verify_render.py", "tools/fetch_media.py"):
                result = run(copy / "runtime" / script, "--help", cwd=temp)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_styleboard_image_links_decode(self):
        import re
        board = ROOT / "styleboard/README.md"
        for target in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", board.read_text(encoding="utf-8")):
            with Image.open(board.parent / target) as im:
                im.load()

    def test_shipped_images_decode(self):
        for config in [*ROOT.glob("films/*/launch-film.json"), *ROOT.glob("styles/*/templates/study.json")]:
            for key in media_keys(json.loads(config.read_text(encoding="utf-8"))["media"]):
                with Image.open(config.parent / "media" / (key + ".jpg")) as im:
                    self.assertEqual(im.format, "JPEG")
                    im.load()


class PreflightTests(unittest.TestCase):
    def test_missing_corrupt_or_unsupported_inputs_preserve_output(self):
        fixture = ROOT / "styles/blockbuster-promo-video/templates"
        base = json.loads((fixture / "study.json").read_text())
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "existing.mp4"
            out.write_bytes(b"previous export")
            for fields, error in [({"duration_sec": 0}, "duration_sec"), ({"bpm": -100}, "bpm"),
                                  ({"width": 1920}, "width"), ({"height": 1920}, "height"),
                                  ({"fps": 60}, "fps"), ({}, "ridge.jpg")]:
                config = Path(temp) / "film.json"
                config.write_text(json.dumps({**base, **fields}))
                result = run(ROOT / "core/render/render_blockbuster.py", "--config", config,
                             "--media", temp, "--output", out)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(error, result.stderr)
                self.assertEqual(out.read_bytes(), b"previous export")
            for key in ("ridge", "grain"):
                (Path(temp) / (key + ".jpg")).write_bytes(b"not a jpeg")
            result = run(ROOT / "core/render/render_blockbuster.py", "--config", config, "--media", temp, "--output", out)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("ridge.jpg", result.stderr)
            self.assertEqual(out.read_bytes(), b"previous export")

    def test_system_fonts_cover_the_neutral_starter(self):
        from fonts import storyboard_fonts
        from PIL import ImageFont
        config = ROOT / "styles/blockbuster-promo-video/templates/study.json"
        fonts = storyboard_fonts(json.loads(config.read_text()), Namespace(font_display=None, font_mono=None, font_cjk=None))
        for font in fonts:
            self.assertIsNotNone(ImageFont.truetype(font, size=24).getmask("Field notes").getbbox())

    def test_glyph_coverage(self):
        from fonts import select_font
        with patch("fonts.Path.is_file", return_value=True), patch("fonts.TTFont") as font:
            font.return_value.__enter__.return_value.getBestCmap.return_value = {65: "A"}
            self.assertEqual(select_font("cjk", None, ["latin.ttf"], "A"), "latin.ttf")
            with self.assertRaisesRegex(ValueError, "--font-cjk"):
                select_font("cjk", "latin.ttf", [], "泳池")


class TimelineTests(unittest.TestCase):
    def test_shared_grid_and_complete_finale(self):
        self.assertEqual(Timeline().beats, (0, 15, 30, 81, 102, 128))
        self.assertEqual(Timeline(30, 120).frame_edges, (0, 105, 210, 570, 720, 900))
        for duration, bpm in [(30, 128), (60, 96), (45.1, 137), (90, 110)]:
            clock = Timeline(duration, bpm)
            for cue in (0, 15, 30, 81, 101.55, 102, 105.7, 128):
                self.assertAlmostEqual(clock.reference(clock.cue(cue)), cue)
            self.assertLess(clock.cue(105.7) * clock.beat_sec, duration)
            self.assertEqual(clock.frames, round(duration * 30))

    def test_both_scores_hit_the_retimed_blackout_and_reveal(self):
        import numpy as np
        import wave
        from render_blockbuster import synthesize_audio
        from archive_score import synthesize_archive_audio
        clock = Timeline(30, 120)
        with tempfile.TemporaryDirectory() as temp:
            wav = str(Path(temp) / "check.wav")
            for synth, extra in ((synthesize_audio, ()), (synthesize_archive_audio, (3, 4))):
                synth(wav, clock.duration, clock.bpm, *extra)
                with wave.open(wav) as stream:
                    rate = stream.getframerate()
                    self.assertEqual(stream.getnframes(), 30 * rate)
                    pcm = np.frombuffer(stream.readframes(stream.getnframes()), dtype="<i2").reshape(-1, 2)
                start = round(clock.cue(101.55) * clock.beat_sec * rate)
                drop = round(clock.cue(102) * clock.beat_sec * rate)
                self.assertFalse(pcm[start + 1:drop - 1].any())
                self.assertTrue(pcm[drop:drop + rate // 4].any())
                self.assertTrue(pcm[-rate:-rate // 2].any())


class FetchTests(unittest.TestCase):
    def test_search_skips_unlicensed_and_records_attribution(self):
        info = {"width": 1200, "height": 800, "mime": "image/jpeg", "url": "https://example.org/image",
                "descriptionurl": "https://example.org/page"}
        meta = {"Artist": {"value": "<b>A. Artist</b>"}, "LicenseShortName": {"value": "CC BY 4.0"},
                "LicenseUrl": {"value": "https://creativecommons.org/licenses/by/4.0/"}}
        pages = {"1": {"index": 1, "title": "Unknown", "imageinfo": [info]},
                 "2": {"index": 2, "title": "Ridge", "imageinfo": [{**info, "extmetadata": meta}]}}
        responses = [io.BytesIO(json.dumps({"query": {"pages": pages}}).encode()),
                     io.BytesIO((ROOT / "styles/blockbuster-promo-video/templates/media/ridge.jpg").read_bytes())]
        with tempfile.TemporaryDirectory() as temp, patch.object(fetch_media, "request", side_effect=responses):
            out = Path(temp) / "images"
            fetch_media.prepare({"media": [{"key": "pic", "source": "wiki", "query": "ridge"}]}, out)
            entry, = json.loads((out / "credits.json").read_text())
            self.assertEqual((entry["file"], entry["author"], entry["license"]), ("pic.jpg", "A. Artist", "CC BY 4.0"))
            self.assertEqual(entry["source_page"], info["descriptionurl"])
            with Image.open(out / "pic.jpg") as im:
                im.load()

    def test_explicit_local_image_wins_over_search(self):
        sources = ROOT / "styles/blockbuster-promo-video/templates/media"
        with tempfile.TemporaryDirectory() as temp, patch.object(fetch_media, "request", side_effect=AssertionError):
            out = Path(temp) / "media"
            fetch_media.prepare({"media": [{"key": "a", "local_file": "ridge.jpg", "query": "sand"}]}, out, sources)
            self.assertEqual((out / "a.jpg").read_bytes(), (sources / "ridge.jpg").read_bytes())

    def test_partial_fetch_is_not_published(self):
        valid = (ROOT / "styles/blockbuster-promo-video/templates/media/ridge.jpg").read_bytes()
        with tempfile.TemporaryDirectory() as temp, patch.object(fetch_media, "request", side_effect=[io.BytesIO(valid), OSError("offline")]):
            out = Path(temp) / "media"
            out.mkdir()
            cfg = {"media": [{"key": k, "source_url": "https://example.org/" + k} for k in ("a", "b")],
                   "source_credit": {"author": "A", "license": "CC0", "license_url": "https://example.org/terms"}}
            with self.assertRaisesRegex(OSError, "offline"):
                fetch_media.prepare(cfg, out)
            self.assertEqual(list(out.iterdir()), [])

    def test_direct_sources_require_credits_and_keys_stay_inside_media_dir(self):
        with self.assertRaisesRegex(ValueError, "author"):
            fetch_media.asset_record({"key": "a", "source_url": "https://example.org/image.jpg"}, {})
        for keys in (["../other"], ["a", "A"], ["CON"]):
            with self.assertRaises(ValueError):
                media_keys([{"key": key} for key in keys])
