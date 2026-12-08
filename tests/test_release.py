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
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugin/skills/density-video"
STARTER = ROOT / "styles/blockbuster-promo-video/templates"
sys.path.insert(0, str(ROOT / "tools"))
import fetch_media
from case_catalog import read_catalog, search, select_case
from render_bauhaus_3d import build_preview
from bauhaus import STYLE as BAUHAUS_STYLE, TEMPLATE as BAUHAUS_TEMPLATES, frame_edges, reel_config
from storyboard import Timeline, load_config, media_entries, validate_storyboard


def run(*args, cwd=None, encoding=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding=encoding)


class DistributionTests(unittest.TestCase):
    def test_package_matches_sources_and_marketplace(self):
        result = run(ROOT / "tools/package_skill.py", "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"][0]
        manifest = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        version = manifest["version"]
        self.assertEqual(manifest["name"], SKILL.name)
        self.assertEqual(market["name"], SKILL.name)
        self.assertEqual(market["source"], {
            "source": "archive",
            "url": f"{manifest['repository']}/releases/download/v{version}/{SKILL.name}-plugin-v{version}.zip",
        })
        with patch.dict("os.environ", {"DENSITY_VIDEO_ROOT": "", "DENSITY_FILM_ROOT": ""}):
            result = run(SKILL / "scripts/locate_project.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(Path(result.stdout.strip()).samefile(ROOT))

    def test_installed_skill_runs_without_a_checkout(self):
        with tempfile.TemporaryDirectory(prefix="density skill ") as temp:
            result = run(ROOT / "tools/package_skill.py", "--archive", Path(temp) / "download")
            self.assertEqual(result.returncode, 0, result.stderr)
            path = Path(result.stdout.strip())
            self.assertTrue(path.name.startswith(f"{SKILL.name}-v"))
            with ZipFile(path) as archive:
                members = archive.namelist()
                self.assertEqual({member.split("/")[0] for member in members}, {SKILL.name})
                for relative in ("SKILL.md", "runtime/NOTICE", "runtime/LICENSE", "runtime/DIRECTOR.md",
                                 "runtime/core/render/clips.py",
                                 "runtime/tools/make_film.py",
                                 "runtime/tools/render_bauhaus_3d.py",
                                 "runtime/requirements-bauhaus.txt",
                                 "runtime/styles/bauhaus-3d-reel/templates/media/demo-mark.png",
                                 "runtime/styles/bauhaus-3d-reel/templates/vendor/THREE-LICENSE",
                                 "runtime/styles/blockbuster-promo-video/templates/storyboard.schema.json"):
                    self.assertIn(f"{SKILL.name}/{relative}", members)
                self.assertFalse(any({"renders", "candidate-media"} & set(member.split("/")) for member in members))
                self.assertNotIn(
                    f"{SKILL.name}/runtime/styles/bauhaus-3d-reel/templates/project-recap.json", members
                )
                index = json.loads(archive.read(f"{SKILL.name}/runtime/styleboard/catalog.json"))
                for case in index["cases"].values():
                    story_path = f"{SKILL.name}/runtime/{case['storyboard']}"
                    story = json.loads(archive.read(story_path))
                    for item in media_entries(story.get("media", [])) if "media" in story else ():
                        self.assertIn(f"{story_path.rsplit('/', 1)[0]}/media/{item.filename}", members)
                selected_configs = {case["storyboard"] for case in index["cases"].values()}
                for member in members:
                    if "/films/" in member and member.endswith("/launch-film.json"):
                        self.assertIn(member.split("/runtime/", 1)[1], selected_configs)
                runtime_script = archive.read(f"{SKILL.name}/runtime/core/render/clips.py")
                self.assertEqual(runtime_script, (ROOT / "core/render/clips.py").read_bytes().replace(b"\r\n", b"\n"))
                self.assertIn(b"](runtime/DIRECTOR.md)", archive.read(f"{SKILL.name}/SKILL.md"))
                archive.extractall(temp)
            installed = Path(temp) / SKILL.name
            with patch.dict("os.environ", {"DENSITY_VIDEO_ROOT": "", "DENSITY_FILM_ROOT": ""}):
                result = run(installed / "scripts/locate_project.py", cwd=temp)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(Path(result.stdout.strip()).samefile(installed / "runtime"))
            for override in ("DENSITY_VIDEO_ROOT", "DENSITY_FILM_ROOT"):
                with self.subTest(override=override), patch.dict(
                    "os.environ", {"DENSITY_VIDEO_ROOT": "", "DENSITY_FILM_ROOT": "", override: str(ROOT)}
                ):
                    result = run(installed / "scripts/locate_project.py", cwd=temp)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertTrue(Path(result.stdout.strip()).samefile(ROOT))
            scripts = ("core/render/render_blockbuster.py", "tools/check_environment.py", "tools/fetch_media.py",
                       "tools/make_film.py", "tools/smoke_test.py", "tools/verify_render.py")
            for script in scripts:
                result = run(installed / "runtime" / script, "--help", cwd=temp)
                self.assertEqual(result.returncode, 0, result.stderr)

            catalog_cli = installed / "runtime/tools/case_catalog.py"
            with patch.dict("os.environ", {"PYTHONIOENCODING": "cp1252"}):
                menu = run(catalog_cli, "--styles", cwd=temp, encoding="utf-8")
                self.assertEqual(menu.returncode, 0, menu.stderr)
                options = menu.stdout.splitlines()
                self.assertEqual(len(options), 2)
                self.assertTrue(options[0].startswith("1. Blockbuster 五幕发布片"))
                self.assertTrue(options[1].startswith("2. Bauhaus 3D Reel"))
                for style, query, expected in (
                    ("blockbuster-promo-video", "logo", {"reel-01"}),
                    ("bauhaus-3d-reel", "photo", {"brand-reveal"}),
                ):
                    with self.subTest(style=style):
                        cases = run(catalog_cli, "--style", style, "--query", query, cwd=temp, encoding="utf-8")
                        self.assertEqual(cases.returncode, 0, cases.stderr)
                        case_ids = {line.split()[0] for line in cases.stdout.splitlines() if " | " in line}
                        self.assertEqual(case_ids, expected)

    def test_claude_plugin_distributes_the_same_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            skill = run(ROOT / "tools/package_skill.py", "--archive", temp)
            plugin = run(ROOT / "tools/package_skill.py", "--plugin-archive", temp)
            self.assertEqual(skill.returncode, 0, skill.stderr)
            self.assertEqual(plugin.returncode, 0, plugin.stderr)
            with ZipFile(skill.stdout.strip()) as skill_zip, ZipFile(plugin.stdout.strip()) as plugin_zip:
                manifest = json.loads(plugin_zip.read(f"{SKILL.name}/.claude-plugin/plugin.json"))
                self.assertEqual(manifest["name"], SKILL.name)
                self.assertEqual(len(plugin_zip.namelist()), len(skill_zip.namelist()) + 1)
                for member in skill_zip.namelist():
                    self.assertEqual(skill_zip.read(member), plugin_zip.read(f"{SKILL.name}/skills/{member}"))

    def test_styleboard_image_links_decode(self):
        import re
        board = ROOT / "styleboard/README.md"
        for target in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", board.read_text(encoding="utf-8")):
            with Image.open(board.parent / target) as im:
                im.load()

    def test_case_choice_depends_on_material_and_score(self):
        catalog = read_catalog()
        def shortlist(brief):
            return [case["id"] for case in search(catalog, brief)]
        self.assertEqual(shortlist("有照片和几段视频，要做年度回顾")[0], "reel-01")
        self.assertEqual(shortlist("只有 Logo 和季度数字"), ["brand-reveal"])
        self.assertEqual(shortlist("年度回顾"), ["reel-01"])
        case, style = select_case(catalog, "brand-reveal")
        self.assertTrue(case["storyboard"].endswith("/brand-reveal.json"))
        self.assertEqual(style["scores"], {style["default_score"]: "配乐"})
        with self.assertRaises(ValueError):
            select_case(catalog, "brand-reveal", "original")
        with self.assertRaises(ValueError):
            select_case(catalog, "reel-01", "groove")

    def test_shipped_images_decode(self):
        for config in [*ROOT.glob("films/*/launch-film.json"), STARTER / "study.json"]:
            storyboard = load_config(config)
            if storyboard.get("style") == BAUHAUS_STYLE:
                reel_config(storyboard, config.parent)
                continue
            _, entries = validate_storyboard(storyboard)
            for entry in entries:
                path = config.parent / "media" / entry.filename
                if entry.format == "jpg":
                    with Image.open(path) as im:
                        self.assertEqual(im.format, "JPEG")
                        im.load()
                else:
                    self.assertTrue(path.is_file(), path)


class BauhausTests(unittest.TestCase):
    def test_custom_shots_compile_to_contiguous_frames_in_storyboard_order(self):
        source = {"style": BAUHAUS_STYLE, "brand_word": "DENSITY", "fps": 30, "rhythm": "exact",
                  "shots": [{"scene": "grid", "duration_sec": 2.55}, {"scene": "flow", "duration_sec": 3.4},
                            {"scene": "grid", "duration_sec": 4.05}],
                  "grid_values": [0, 35, 25], "end_mode": "hold"}
        reel = reel_config(source)
        self.assertEqual(frame_edges(reel), (0, 76, 178, 300))
        self.assertEqual([shot["scene"] for shot in reel["timeline"]], ["grid", "flow", "grid"])
        self.assertEqual(reel["grid_values"], [0, 35, 25])
        self.assertEqual(reel["end_mode"], "hold")
        with self.assertRaisesRegex(ValueError, "must match the sum"):
            reel_config({**source, "duration_sec": 12})
        with self.assertRaisesRegex(ValueError, "grid_values requires"):
            reel_config({**source, "shots": [{"scene": "end", "duration_sec": 10}]})

    def test_logo_is_embedded_and_resolved_relative_to_the_storyboard(self):
        storyboard = BAUHAUS_TEMPLATES / "brand-reveal.json"
        reel = reel_config(load_config(storyboard), storyboard.parent)
        self.assertTrue(reel["logo_data"].startswith("data:image/png;base64,"))
        self.assertEqual(frame_edges(reel), (0, 109, 273, 382, 464, 627, 736))
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "logo_png"):
                reel_config(load_config(storyboard), Path(temp))

    def test_beat_cuts_and_action_cues_share_the_timeline(self):
        reel = reel_config({"style": BAUHAUS_STYLE, "brand_word": "DENSITY", "fps": 60, "bpm": 120,
                            "shots": [{"scene": "type", "duration_sec": 1.8}, {"scene": "form", "beats": 6},
                                      {"scene": "grid", "beats": 8}, {"scene": "end", "beats": 4}]})
        self.assertEqual(frame_edges(reel), (0, 105, 285, 525, 648))
        for shot in reel["timeline"]:
            frames = [frame for frame, _ in shot["cues"]]
            self.assertEqual((frames[0], frames[-1]), (shot["start"], shot["end"]))
            self.assertEqual(frames, sorted(set(frames)))
            for frame in frames[1:-1]:
                self.assertLessEqual(abs(frame - round(frame / 7.5) * 7.5), 0.5)

    def test_installed_preview_needs_no_network_and_escapes_storyboard_text(self):
        with tempfile.TemporaryDirectory() as temp:
            preview = Path(temp) / "preview.html"
            config = reel_config({"style": BAUHAUS_STYLE, "brand_word": "DENSITY", "hud_title": "</script>"})
            build_preview(config, preview)
            html = preview.read_text(encoding="utf-8")
            self.assertNotIn('<script src=', html)
            self.assertNotIn('/*__THREE_SOURCE__*/', html)
            self.assertIn(r'"hud_title": "\u003c/script>"', html)
        for fields in ({"duration_sec": 21}, {"fps": False}, {"theme": "unknown"}, {"brand_word": " "}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                reel_config({**config, **fields})


class PreflightTests(unittest.TestCase):
    def test_make_film_stops_at_preflight_and_preserves_a_previous_export(self):
        storyboard = load_config(STARTER / "study.json")
        storyboard["chapters"][0]["media_index"] = 99
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "launch-film.json"
            config.write_text(json.dumps(storyboard), encoding="utf-8")
            output = config.parent / "renders" / "launch-film-archive.mp4"
            output.parent.mkdir()
            output.write_bytes(b"previous archive export")
            result = run(ROOT / "tools/make_film.py", "--config", config, "--score", "archive", cwd=temp)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("chapters[0].media_index", result.stderr)
            self.assertIn("stopped at check_environment.py", result.stderr)
            self.assertEqual(output.read_bytes(), b"previous archive export")

    def test_missing_corrupt_or_unsupported_inputs_preserve_output(self):
        base = load_config(STARTER / "study.json")
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "existing.mp4"
            out.write_bytes(b"previous export")
            for fields, error in [({"duration_sec": 0}, "duration_sec"), ({"bpm": -100}, "bpm"),
                                  ({"width": 1920}, "width"), ({"height": 1920}, "height"),
                                  ({"fps": 60}, "fps"), ({"slams": []}, "slams"), ({}, "ridge.jpg")]:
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

    def test_invalid_index_fails_in_preflight_and_before_auto_fetch(self):
        storyboard = load_config(STARTER / "study.json")
        storyboard["chapters"][0]["media_index"] = 2
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "film.json"
            config.write_text(json.dumps(storyboard), encoding="utf-8-sig")
            output = Path(temp) / "renders" / "film.mp4"
            result = run(ROOT / "tools/check_environment.py", "--config", config)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("chapters[0].media_index must be an integer from 0 to 1", result.stderr)
            result = run(ROOT / "core/render/render_blockbuster.py", "--config", config, "--output", output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("chapters[0].media_index must be an integer from 0 to 1", result.stderr)
            self.assertFalse(output.parent.exists())

    def test_rejects_invalid_storyboard_fields(self):
        storyboard = load_config(STARTER / "study.json")
        cases = [
            ({"accent_rgb": [1, 2, 256]}, "accent_rgb"),
            ({"opening_word": 5}, "opening_word"),
            ({"slams": [{"text": "Test", "dark": "false"}]}, r"slams\[0\]\.dark"),
            ({"slams": [{"text": "Test", "flash_media_index": -1}]}, r"slams\[0\]\.flash_media_index"),
            ({"chapters": []}, "chapters"),
            ({"climax_stamps": []}, "climax_stamps"),
            ({"outro": {**storyboard["outro"], "media_index": True}}, r"outro\.media_index"),
        ]
        for fields, field in cases:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                validate_storyboard({**storyboard, **fields})

    def test_preflight_decodes_local_jpegs(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "ridge.jpg").write_bytes(b"corrupt")
            result = run(ROOT / "tools/check_environment.py", "--config", STARTER / "study.json", "--media", temp)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Invalid storyboard JPEG", result.stderr)
            self.assertIn("ridge.jpg", result.stderr)

    def test_invalid_clip_fields_fail_before_media_lookup(self):
        for fields, error in (
            ({"format": "mov"}, "format"),
            ({"start_sec": 0.5}, "require MP4"),
            ({"format": "mp4", "start_sec": True}, "start_sec"),
            ({"format": "mp4", "start_sec": 1, "end_sec": 0.9}, "end_sec"),
            ({"format": "mp4", "source_second": 0}, "source_second"),
        ):
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, error):
                media_entries([{"key": "motion", **fields}])

    def test_system_fonts_cover_the_neutral_starter(self):
        from fonts import storyboard_fonts
        from PIL import ImageFont
        fonts = storyboard_fonts(load_config(STARTER / "study.json"), Namespace(font_display=None, font_mono=None, font_cjk=None))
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


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requires FFmpeg and ffprobe")
class MixedMediaTests(unittest.TestCase):
    def test_mp4_trim_playback_hold_and_reuse_in_capsule(self):
        with tempfile.TemporaryDirectory(prefix="density mixed ") as temp:
            workspace = Path(temp)
            clip = workspace / "portrait source.MP4"
            colors = (
                "color=red:s=96x160:r=24:d=1.75,"
                "drawbox=color=lime:t=fill:enable='gte(t,0.5)',"
                "drawbox=color=blue:t=fill:enable='gte(t,1)',"
                "drawbox=color=yellow:t=fill:enable='gte(t,1.25)'"
            )
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", colors,
                            "-f", "lavfi", "-i", "sine=frequency=1600:duration=1.75",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(clip)], check=True)

            storyboard = load_config(STARTER / "study.json")
            storyboard.update(duration_sec=9, bpm=120, media=[
                {"key": "ridge", "local_file": str(STARTER / "media/ridge.jpg")},
                {"key": "motion", "local_file": clip.name, "start_sec": 0.5, "end_sec": 1.25},
            ])
            storyboard["chapters"][0]["media_index"] = 1
            storyboard["chapters"][1]["media_index"] = 0
            storyboard["outro"]["media_index"] = 1
            config = workspace / "launch-film.json"
            config.write_text(json.dumps(storyboard), encoding="utf-8")
            media = workspace / "media"
            prepare = run(ROOT / "tools/fetch_media.py", "--config", config, "--out", media, cwd=workspace)
            self.assertEqual(prepare.returncode, 0, prepare.stderr)
            self.assertEqual((media / "motion.mp4").read_bytes(), clip.read_bytes())
            credits = json.loads((media / "credits.json").read_text(encoding="utf-8"))
            self.assertEqual([entry["file"] for entry in credits], ["ridge.jpg", "motion.mp4"])

            result = run(ROOT / "tools/make_film.py", "--config", config, cwd=workspace)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('"ok": true', result.stdout)
            self.assertEqual(len(list((workspace / "renders/review").glob("*.jpg"))), 5)

            video = workspace / "renders/launch-film.mp4"
            chapter_start = Timeline(9, 120).frame_edges[2] / 30
            capsule_start = Timeline(9, 120).frame_edges[4] / 30
            for seconds, channel in ((chapter_start + 0.25, 1), (chapter_start + 0.65, 2),
                                     (chapter_start + 1.25, 2), (capsule_start + 0.25, 1)):
                with self.subTest(seconds=seconds):
                    rgb = subprocess.check_output([
                        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(seconds), "-i", str(video),
                        "-vf", "crop=2:2:640:360", "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
                    ])[:3]
                    self.assertEqual(len(rgb), 3)
                    self.assertGreater(rgb[channel], max(value for i, value in enumerate(rgb) if i != channel) + 80)

            exported = video.read_bytes()
            prepared_clip = media / "motion.mp4"
            collision = run(ROOT / "core/render/render_blockbuster.py", "--config", config,
                            "--media", media, "--output", prepared_clip, cwd=workspace)
            self.assertNotEqual(collision.returncode, 0)
            self.assertIn("cannot overwrite a storyboard media input", collision.stderr)
            self.assertEqual(prepared_clip.read_bytes(), clip.read_bytes())

            prepared_clip.write_bytes(b"damaged clip")
            failed = run(ROOT / "tools/make_film.py", "--config", config, cwd=workspace)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Invalid storyboard MP4", failed.stderr)
            self.assertIn("motion.mp4", failed.stderr)
            self.assertEqual(video.read_bytes(), exported)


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
                media_entries([{"key": key} for key in keys])
