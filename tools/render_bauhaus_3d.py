"""Build an offline Bauhaus preview and render a frame-stepped MP4."""

import argparse
import base64
from bisect import bisect_right
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import wave

from check_environment import media_tools
from verify_render import HEIGHT, WIDTH, verify_video
from bauhaus import TEMPLATE, frame_edges, reel_config
from storyboard import load_config


BAUHAUS_SCORES = ("original", "groove")


def add_groove(stereo, timeline, fps, beat_sec, sample_rate):
    """Arrange version C over the original drums, following the actual shot cuts."""
    import numpy as np

    rng = np.random.default_rng(173)

    def play(time, samples, pan=0):
        start = round(time * sample_rate)
        count = min(len(samples), len(stereo) - start)
        if count > 0:
            stereo[start:start + count] += samples[:count, None] * np.sqrt([1 - pan, 1 + pan])

    def bass_stab(time, frequency, gain, duration, pan=0):
        clock = np.arange(round(duration * sample_rate)) / sample_rate
        phase = 2 * np.pi * frequency * clock
        voice = np.sin(phase) + 0.65 * np.sin(2 * phase) + 0.4 * np.sin(3 * phase) + 0.16 * np.sin(5 * phase)
        envelope = (1 - np.exp(-clock * 750)) * np.exp(-clock * 18) * np.minimum((duration - clock) / 0.016, 1)
        play(time, gain * voice * envelope, pan)

    def rim_hit(time, gain):
        clock = np.arange(round(0.075 * sample_rate)) / sample_rate
        voice = np.sin(2 * np.pi * 480 * clock) + 0.45 * np.sin(2 * np.pi * 815 * clock)
        voice += 0.32 * rng.normal(size=len(clock))
        play(time, gain * voice * (1 - np.exp(-clock * 1600)) * np.exp(-clock * 72), 0.12)

    has_end_card = len(timeline) > 1 and timeline[-1]["scene"] == "end"
    middle = timeline[1:-1] if has_end_card else timeline[1:]
    bass_pattern = ((0.5, 87.31, 0.124, 0.113), (1.25, 103.83, 0.077, 0.08), (1.75, 77.78, 0.107, 0.088))
    for shot in middle:
        if shot["scene"] == "end":
            continue
        start, end = shot["start"] / fps, shot["end"] / fps
        for pair in np.arange(start, end, 2 * beat_sec):
            for offset, frequency, gain, duration in bass_pattern:
                time = pair + offset * beat_sec
                if time + duration < end - 0.055 and (shot["scene"] != "form" or offset != 1.25):
                    bass_stab(time, frequency, gain, duration, -0.12)
        if shot["scene"] in ("grid", "flow") and end - start >= beat_sec / 2:
            rim_hit(end - beat_sec / 2, 0.11)
            rim_hit(end - beat_sec / 4, 0.17)

    if has_end_card:
        reveal = timeline[-1]["start"] / fps
        start = max(0, round((reveal - beat_sec / 4) * sample_rate))
        end = round(reveal * sample_rate)
        attenuation = np.maximum(0.055, np.exp(-np.arange(end - start) / (sample_rate * 0.015)))
        stereo[start:end] *= attenuation[:, None]
        bass_stab(reveal, 130.81, 0.22, 0.19)
        bass_stab(reveal + 0.75 * beat_sec, 87.31, 0.105, 0.09)
        bass_stab(reveal + beat_sec, 130.81, 0.12, 0.13)


def synthesize_score(wav_path, config, *, score="original"):
    if score not in BAUHAUS_SCORES:
        raise ValueError(f"Unknown Bauhaus score: {score}")
    import numpy as np

    sr = 44100
    duration = config["duration_sec"]
    beat_sec = 60.0 / config["bpm"]
    n = int(sr * duration)
    mix_l = np.zeros(n, dtype=np.float32)
    mix_r = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(202612)

    def add(s_t: float, sl: np.ndarray, pan: float = 0) -> None:
        i0 = int(s_t * sr)
        i1 = min(n, i0 + len(sl))
        if i0 >= n or i1 <= i0:
            return
        mix_l[i0:i1] += sl[: i1 - i0] * (1 - pan)
        mix_r[i0:i1] += sl[: i1 - i0] * (1 + pan)

    def kick(amp: float = 0.88) -> np.ndarray:
        dt = np.linspace(0, 0.22, int(sr * 0.22), endpoint=False, dtype=np.float32)
        ph = 2 * np.pi * np.cumsum(42.0 + 155.0 * np.exp(-dt * 38.0)) / sr
        return (np.sin(ph) * np.exp(-dt * 12.5) + np.sin(2 * np.pi * 1500 * dt) * np.exp(-dt * 200.0) * 0.22) * amp

    def clap(amp: float = 0.44) -> np.ndarray:
        dt = np.linspace(0, 0.11, int(sr * 0.11), endpoint=False, dtype=np.float32)
        return (rng.normal(0, 0.7, len(dt)).astype(np.float32) * np.exp(-dt * 36.0)) * amp

    def hat(amp: float = 0.14) -> np.ndarray:
        dt = np.linspace(0, 0.045, int(sr * 0.045), endpoint=False, dtype=np.float32)
        return np.diff(rng.normal(0, 1.0, len(dt)).astype(np.float32), prepend=0.0) * np.exp(-dt * 75.0) * amp

    def sub_hit(dur: float = 1.8, freq: float = 55.0, amp: float = 0.75) -> np.ndarray:
        dt = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
        sig = np.tanh((np.sin(2 * np.pi * freq * dt) + 0.55 * np.sin(2 * np.pi * freq * 2.004 * dt)) * 1.6)
        return sig * np.clip(dt / 0.02, 0, 1) * np.exp(-dt * 1.8) * amp

    def bass(freq: float) -> np.ndarray:
        dt = np.arange(round(sr * beat_sec * 0.53), dtype=np.float32) / sr
        phase = 2 * np.pi * freq * dt
        voice = np.sin(phase) + 0.29 * np.sin(2 * phase) + 0.15 * np.sin(3 * phase)
        return voice * np.minimum(dt / 0.006, 1) * np.maximum(1 - dt / dt[-1], 0) ** 2

    ks, cs = kick(), clap()
    hats = [hat() for _ in range(4)]
    riff = [bass(f) for f in (43.65, 43.65, 51.91, 38.89)]
    timeline = config["timeline"]
    fps = config["fps"]
    starts = [shot["start"] / fps for shot in timeline]
    cuts = starts[1:]
    finale = starts[-1] if timeline[-1]["scene"] == "end" and len(timeline) > 1 else duration
    add(0, sub_hit(min(0.55, timeline[0]["end"] / fps), 43.65, 0.28))
    def near_cut(time, gap):
        return any(abs(start - time) < gap for start in cuts)

    for b in range(int(np.ceil(finale / beat_sec))):
        t_cur = b * beat_sec
        scene = timeline[bisect_right(starts, t_cur) - 1]["scene"]
        high_energy = scene in ("grid", "flow", "light")
        if not near_cut(t_cur, beat_sec * 0.24):
            if high_energy or b % 2 == 0:
                add(t_cur, ks * (0.72 if b % 4 == 0 else 0.55 if high_energy else 0.46))
            if b % 4 in (1, 3) and scene != "type":
                add(t_cur + 0.012, cs * 0.64, pan=-0.08)
        offbeat = t_cur + beat_sec / 2
        if offbeat < finale and not near_cut(offbeat, beat_sec * 0.22):
            add(offbeat, riff[b % 4] * (0.36 if high_energy else 0.25))
        for step in ((1, 2, 3) if high_energy else (2,)):
            time = t_cur + step * beat_sec / 4
            if time < finale and not near_cut(time, beat_sec * 0.13):
                add(time, hats[(b + step) % 4] * (0.92 if step == 2 else 0.38), pan=0.27 if step == 2 else -0.24)

    for index, start in enumerate(cuts, 1):
        add(start, ks * (0.93 if start == finale else 0.82))
        if timeline[index]["scene"] != "end":
            add(start + 0.012, cs * 0.47, pan=0.19)
        pickup = start - beat_sec / 4
        if pickup > 0:
            add(pickup, hats[index % 4] * 0.78, pan=-0.38)
    if finale < duration:
        add(finale, sub_hit(duration - finale, 43.65, 0.60))

    mix_l = np.tanh(mix_l * 0.95)
    mix_r = np.tanh(mix_r * 0.95)
    peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r))) + 1e-6
    stereo = np.stack([mix_l / peak * 0.90, mix_r / peak * 0.90], axis=-1)
    if score == "groove":
        add_groove(stereo, timeline, fps, beat_sec, sr)
        ceiling = 0.875
        stereo *= 10 ** (0.8 / 20) / max(1, np.max(np.abs(stereo)) / ceiling)
        # Match the audition's level while rounding off the loudest sample peaks.
        knee = 0.76
        magnitude = np.abs(stereo)
        excess = np.maximum(magnitude - knee, 0)
        stereo = np.sign(stereo) * (np.minimum(magnitude, knee) + (ceiling - knee) * np.tanh(excess / (ceiling - knee)))
    stereo[:441] *= np.linspace(0, 1, 441)[:, None]
    stereo[-4410:] *= np.linspace(1, 0, 4410)[:, None]
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_preview(config, path):
    html = (TEMPLATE / "showreel_engine.html").read_text(encoding="utf-8")
    three = (TEMPLATE / "vendor/three.min.js").read_text(encoding="utf-8")
    license_text = (TEMPLATE / "vendor/THREE-LICENSE").read_text(encoding="utf-8")
    three = "/*\n" + license_text + "*/\n" + three
    config_json = json.dumps(config, ensure_ascii=True).replace("<", r"\u003c")
    html = re.sub(r"/\*__CONFIG_JSON__\*/.*?/\*__END_CONFIG__\*/", lambda _: config_json, html, count=1, flags=re.S)
    path.write_text(html.replace("/*__THREE_SOURCE__*/", three, 1), encoding="utf-8")


def render_mp4(config, boundaries, preview, score, video, *, software_gl=False, frame_range=None):
    try:
        from playwright.sync_api import Error as BrowserError, sync_playwright
    except ImportError as exc:
        raise ValueError("Install requirements-bauhaus.txt and run playwright install chromium for MP4 export.") from exc

    flags = ["--enable-webgl", "--enable-unsafe-swiftshader"]
    if software_gl:
        flags.append("--use-angle=swiftshader")
    fps = config["fps"]
    first, stop = frame_range or (0, boundaries[-1])
    audio_window = ["-ss", str(first / fps), "-t", str((stop - first) / fps)] if frame_range else []
    cmd = [
        "ffmpeg", "-nostdin", "-v", "error", "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "pipe:0",
        *audio_window, "-i", str(score), "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(video),
    ]

    browser_errors = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(args=flags)
            try:
                page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, offline=True)
                page.on("pageerror", lambda error: browser_errors.append(str(error)))
                page.on("console", lambda msg: browser_errors.append(msg.text) if msg.type == "error" else None)
                page.add_init_script("window.__HEADLESS_STEP__ = true")
                page.goto(preview.as_uri(), wait_until="load")
                if browser_errors:
                    raise ValueError(browser_errors[0])
                page.wait_for_function("window.__REEL_READY__ === true || window.__REEL_ERROR__", timeout=15_000)
                if error := page.evaluate("window.__REEL_ERROR__"):
                    raise ValueError(error)
                with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
                    try:
                        for start in range(first, stop, 8):
                            end = min(start + 8, stop)
                            timestamps = [frame / fps for frame in range(start, end)]
                            frames = page.evaluate("times => times.map(t => window.captureReelFrame(t))", timestamps)
                            if browser_errors:
                                raise ValueError(browser_errors[0])
                            for frame in frames:
                                encoder.stdin.write(base64.b64decode(frame, validate=True))
                            if any(start <= edge < end for edge in boundaries[:-1]):
                                print(f"[RENDER] {end}/{boundaries[-1]} frames", flush=True)
                        encoder.stdin.close()
                        if encoder.wait():
                            raise ValueError("FFmpeg could not encode the Bauhaus reel.")
                    except BaseException:
                        encoder.kill()
                        raise
            finally:
                browser.close()
    except BrowserError as exc:
        detail = browser_errors[0] if browser_errors else str(exc)
        raise ValueError(f"Chromium could not render the reel: {detail}") from exc


def make_reel(config, output, *, score_profile="original", preview_only=False, software_gl=False):
    output = output.resolve()
    if output.suffix.lower() != ".mp4":
        raise ValueError("--output must specify an MP4 file for the reel.")
    fps = config["fps"]
    boundaries = frame_edges(config)
    out_dir = output.parent
    if not preview_only:
        media_tools()
    out_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="bauhaus-", dir=out_dir) as temporary:
        staging = Path(temporary)
        preview, score = staging / "preview.html", staging / "score.wav"
        build_preview(config, preview)
        synthesize_score(str(score), config, score=score_profile)
        if not preview_only:
            video = staging / output.name
            report = {"video": str(output), "errors": [], "frames": [],
                      "shots": [shot["scene"] for shot in config["timeline"]]}
            render_mp4(config, boundaries, preview, score, video, software_gl=software_gl)
            verify_video(video, staging / "review", report, boundaries=boundaries, fps=fps,
                         audio_length=config["duration_sec"])
            if report["errors"]:
                raise ValueError("; ".join(report["errors"]))
            review = out_dir / "review"
            review.mkdir(exist_ok=True)
            for frame in report["frames"]:
                source = Path(frame["path"])
                destination = review / source.name
                source.replace(destination)
                frame["path"] = str(destination)
            video.replace(output)
            print(json.dumps({**report, "ok": True}, indent=2))
        preview.replace(out_dir / preview.name)
        score.replace(out_dir / score.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="Directory for MP4, preview and review frames")
    parser.add_argument("--score", choices=BAUHAUS_SCORES, default="original")
    parser.add_argument("--preview-only", action="store_true", help="Generate HTML and WAV without Chromium")
    parser.add_argument("--software-gl", action="store_true", help="Force Chromium's software WebGL renderer")
    args = parser.parse_args()
    try:
        filename = "bauhaus-reel-groove.mp4" if args.score == "groove" else "bauhaus-reel.mp4"
        make_reel(reel_config(load_config(args.config), args.config.parent), args.out / filename,
                  score_profile=args.score, preview_only=args.preview_only, software_gl=args.software_gl)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Bauhaus reel failed: {exc}\n")


if __name__ == "__main__":
    main()
