#!/usr/bin/env python3
"""
JSON-driven 128 BPM Blockbuster Promo Video Renderer (Python + Pillow + NumPy + FFmpeg).
Usage:
  python3 core/render/render_blockbuster.py --config styles/blockbuster-promo-video/templates/study.json --media ./media --output out.mp4
"""

import argparse
from contextlib import ExitStack
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from check_environment import media_tools
from fetch_media import prepare
from clips import clip_frames
from fonts import storyboard_fonts
from photos import read_photo
from storyboard import FORMAT, Timeline, load_config, validate_storyboard

W, H, FPS = FORMAT["width"], FORMAT["height"], FORMAT["fps"]
CANVAS_W, CANVAS_H = 1600, 900

IVORY = (244, 243, 238)
OBSIDIAN = (9, 11, 14)
MUTED = (112, 110, 104)
WHITE = (255, 255, 255)


FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def get_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in FONT_CACHE:
        FONT_CACHE[key] = ImageFont.truetype(path, size)
    return FONT_CACHE[key]


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def ease_out_expo(t: float) -> float:
    t = clamp(t)
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))


def ease_in_expo(t: float) -> float:
    t = clamp(t)
    return 0.0 if t <= 0.0 else (2.0 ** (10.0 * t - 10.0))


def draw_centered(draw: ImageDraw.ImageDraw, text: str, y: int, font, fill, x: int = W // 2) -> None:
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    draw.text((x - (left + right) // 2, y - (top + bottom) // 2), text, font=font, fill=fill)


def vignette():
    yy, xx = np.mgrid[0:CANVAS_H, 0:CANVAS_W].astype(np.float32)
    nx = (xx - CANVAS_W / 2.0) / (CANVAS_W / 2.0)
    ny = (yy - CANVAS_H / 2.0) / (CANVAS_H / 2.0)
    return np.clip(1.0 - 0.42 * (nx * nx * 0.52 + ny * ny * 0.65), 0.34, 1.0)[..., None]


def crop_photo(image):
    iw, ih = image.size
    tr, cr = CANVAS_W / CANVAS_H, iw / ih
    if cr > tr:
        nw = max(1, int(ih * tr))
        x0 = (iw - nw) // 2
        image = image.crop((x0, 0, x0 + nw, ih))
    else:
        nh = max(1, int(iw / tr))
        y0 = (ih - nh) // 2
        image = image.crop((0, y0, iw, y0 + nh))
    return image.resize((CANVAS_W, CANVAS_H), Image.Resampling.LANCZOS)


def grade(image, falloff):
    image = ImageEnhance.Contrast(image).enhance(1.20)
    image = ImageEnhance.Color(image).enhance(1.12)
    arr = np.asarray(image, dtype=np.float32)
    lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
    sh = np.clip(1.0 - lum * 1.65, 0.0, 1.0)
    hi = np.clip((lum - 0.48) * 1.9, 0.0, 1.0)
    arr[..., 0] = arr[..., 0] * (1.0 - 0.10 * sh) + 20.0 * hi
    arr[..., 1] = arr[..., 1] + 4.0 * sh + 7.0 * hi
    arr[..., 2] = arr[..., 2] + 18.0 * sh - 9.0 * hi
    return Image.fromarray(np.clip(arr * falloff, 0, 255).astype(np.uint8), mode="RGB")


class ShotPlayback:
    def __init__(self, media_dir, entries, staging, max_frames):
        self.falloff = vignette()
        self.sources = []
        for index, entry in enumerate(entries):
            path = media_dir / entry.filename
            if entry.format == "mp4":
                source = clip_frames(path, entry, staging / f"clip-{index}",
                                     width=CANVAS_W, height=CANVAS_H, fps=FPS, limit=max_frames)
            else:
                source = grade(crop_photo(read_photo(path)), self.falloff)
            self.sources.append(source)
        self.cut = None
        self.start_frame = 0
        self.last_path = None
        self.last_plate = None

    def sample(self, index, cut, frame, zoom, pan_x=0.0):
        source = self.sources[index]
        if isinstance(source, tuple):
            if cut != self.cut:
                self.cut, self.start_frame = cut, frame
            path = source[min(frame - self.start_frame, len(source) - 1)]
            if path != self.last_path:
                self.last_plate = grade(read_photo(path), self.falloff)
                self.last_path = path
            source = self.last_plate
        return sample_cam(source, zoom, pan_x)


def sample_cam(photo: Image.Image, zoom: float = 1.06, pan_x: float = 0.0, pan_y: float = 0.0) -> Image.Image:
    cw, ch = int(CANVAS_W / zoom), int(CANVAS_H / zoom)
    mdx, mdy = (CANVAS_W - cw) // 2, (CANVAS_H - ch) // 2
    cx = CANVAS_W // 2 + int(pan_x * mdx)
    cy = CANVAS_H // 2 + int(pan_y * mdy)
    x0 = max(0, min(CANVAS_W - cw, cx - cw // 2))
    y0 = max(0, min(CANVAS_H - ch, cy - ch // 2))
    return photo.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.Resampling.BILINEAR)


def build_scrim() -> Image.Image:
    s_arr = np.zeros((H, W, 4), dtype=np.uint8)
    for y in range(H):
        if y < 145:
            s_arr[y, :, 3] = int(185 * (1.0 - y / 145.0))
        elif y > H - 235:
            s_arr[y, :, 3] = int(220 * ((y - (H - 235)) / 235.0) ** 1.15)
        s_arr[y, :, 0:3] = (8, 10, 14)
    return Image.fromarray(s_arr, mode="RGBA")


def synthesize_audio(wav_path: str, duration: float, bpm: float) -> None:
    sr = 44100
    timeline = Timeline(duration, bpm)
    beat_sec = timeline.beat_sec
    _, titles, chapters, climax, finale, _ = timeline.beats
    n = int(sr * duration)
    rng = np.random.default_rng(2026)
    mix_l = np.zeros(n, dtype=np.float32)
    mix_r = np.zeros(n, dtype=np.float32)

    def add_seg(start_s: float, sl: np.ndarray, sr_sig: np.ndarray | None = None) -> None:
        if sr_sig is None:
            sr_sig = sl
        i0 = int(start_s * sr)
        i1 = min(n, i0 + len(sl))
        if i0 >= n or i1 <= i0:
            return
        mix_l[i0:i1] += sl[: i1 - i0]
        mix_r[i0:i1] += sr_sig[: i1 - i0]

    def make_kick(amp: float = 0.85) -> np.ndarray:
        dt = np.linspace(0, 0.25, int(sr * 0.25), endpoint=False, dtype=np.float32)
        freq = 40.0 + 145.0 * np.exp(-dt * 35.0)
        ph = 2 * np.pi * np.cumsum(freq) / sr
        click = np.sin(2 * np.pi * 1300 * dt) * np.exp(-dt * 190.0) * 0.25
        return (np.sin(ph) * np.exp(-dt * 11.5) + click) * amp

    def make_snare(amp: float = 0.45) -> np.ndarray:
        dt = np.linspace(0, 0.18, int(sr * 0.18), endpoint=False, dtype=np.float32)
        noise = rng.normal(0, 1.0, len(dt)).astype(np.float32)
        body = np.sin(2 * np.pi * 190.0 * dt) * np.exp(-dt * 28.0) * 0.65
        return (body + noise * np.exp(-dt * 22.0) * 0.78) * amp

    def make_hat(amp: float = 0.14) -> np.ndarray:
        dt = np.linspace(0, 0.05, int(sr * 0.05), endpoint=False, dtype=np.float32)
        hp = np.diff(rng.normal(0, 1.0, len(dt)).astype(np.float32), prepend=0.0)
        return hp * np.exp(-dt * 68.0) * amp

    def make_braaam(dur: float = 2.5, freq: float = 55.0, amp: float = 0.60) -> np.ndarray:
        dt = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
        sig = (
            np.sin(2 * np.pi * freq * dt)
            + 0.65 * np.sin(2 * np.pi * freq * 2.003 * dt)
            + 0.40 * np.sin(2 * np.pi * freq * 3.0 * dt)
        )
        return np.tanh(sig * 1.5) * np.clip(dt / 0.05, 0, 1) * np.exp(-dt * 1.15) * amp

    def make_riser(dur: float = 3.0, amp: float = 0.45) -> np.ndarray:
        dt = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
        p = dt / dur
        freq = 110.0 * (2.0 ** (3.5 * p))
        ph = 2 * np.pi * np.cumsum(freq) / sr
        noise = rng.normal(0, 0.40, len(dt)).astype(np.float32)
        return (np.sin(ph) * 0.55 + noise * 0.45) * (p ** 2.1) * amp

    kick, snare, hat = make_kick(), make_snare(), make_hat()

    # Opening (Beats 0-15)
    add_seg(0.02, make_braaam(2.8, 55.0, 0.60))
    for b in range(math.ceil(titles)):
        bt = b * beat_sec
        add_seg(bt, hat * 1.15)
        add_seg(bt + beat_sec * 0.5, hat * 0.7)
        if b % 2 == 0:
            add_seg(bt, kick * 0.48)
    add_seg(timeline.cue(11.5) * beat_sec, make_riser((titles - timeline.cue(11.5)) * beat_sec, 0.45))

    # Slams (Beats 15-30)
    for b in range(math.ceil(titles), math.ceil(chapters)):
        add_seg(b * beat_sec, kick * 0.90)
        if b % 2 == 1:
            add_seg(b * beat_sec, snare * 0.65)
    add_seg(timeline.cue(27.5) * beat_sec, make_riser((chapters - timeline.cue(27.5)) * beat_sec, 0.45))

    # Chapters (Beats 30-81)
    bass_notes = [73.42, 58.27, 65.41, 87.31]
    arp_notes = [293.66, 440.0, 523.25, 587.33, 523.25, 440.0, 349.23, 293.66]
    for b in range(math.ceil(chapters), math.ceil(climax)):
        bt = b * beat_sec
        rel = b - math.ceil(chapters)
        add_seg(bt, kick * (0.95 if rel % 8 == 0 else 0.78))
        if rel % 2 == 1:
            add_seg(bt, snare * 0.62)
        for s in range(4):
            add_seg(bt + s * (beat_sec / 4.0), hat * (1.0 if s == 2 else 0.55))
        if rel % 8 == 0:
            add_seg(bt, make_braaam(0.8, bass_notes[(rel // 8) % 4], 0.45))
        fb = bass_notes[(rel // 8) % 4]
        for half in range(2):
            dt = np.linspace(0, beat_sec * 0.46, int(sr * beat_sec * 0.46), endpoint=False, dtype=np.float32)
            bs = np.tanh(np.sin(2 * np.pi * fb * dt) * 2.2) * np.exp(-dt * 8.0) * 0.28
            fa = arp_notes[(rel * 2 + half) % len(arp_notes)]
            asig = np.sin(2 * np.pi * fa * dt) * np.exp(-dt * 13.0) * 0.11
            pl, pr = (0.72, 0.35) if half == 0 else (0.35, 0.72)
            add_seg(bt + half * beat_sec * 0.5, bs + asig * pl, bs + asig * pr)

    # Climax Strobe (Beats 81-101.55)
    add_seg(climax * beat_sec, make_riser((timeline.cue(101.5) - climax) * beat_sec, 0.54))
    for b in range(math.ceil(climax), math.ceil(timeline.cue(101))):
        bt = b * beat_sec
        subs = 2 if b < timeline.cue(89) else (4 if b < timeline.cue(96) else 8)
        for s in range(subs):
            add_seg(bt + s * (beat_sec / subs), snare * (0.42 + 0.025 * (timeline.reference(b) - 81)))
        add_seg(bt, kick * 0.85)

    # 0.21s Vacuum Silence before Drop
    mix_l[int(timeline.cue(101.55) * beat_sec * sr) : int(finale * beat_sec * sr)] = 0.0
    mix_r[int(timeline.cue(101.55) * beat_sec * sr) : int(finale * beat_sec * sr)] = 0.0

    # Finale Drop (Beats 102-end)
    drop_t = finale * beat_sec
    add_seg(drop_t, make_braaam(6.0, 73.42, 0.75))
    add_seg(drop_t, kick * 1.0)
    pad_dur = max(0.5, duration - drop_t)
    dt = np.linspace(0, pad_dur, int(sr * pad_dur), endpoint=False, dtype=np.float32)
    chord = sum(np.sin(2 * np.pi * f * dt) for f in [146.83, 220.0, 293.66, 369.99, 440.0]) * 0.075
    penv = np.clip(dt / 0.3, 0.0, 1.0) * np.clip((pad_dur - dt) / 2.6, 0.0, 1.0)
    add_seg(drop_t, chord * penv)

    mix_l = np.tanh(mix_l * 0.95)
    mix_r = np.tanh(mix_r * 0.95)
    peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r))) + 1e-6
    stereo = np.stack([mix_l / peak * 0.90, mix_r / peak * 0.90], axis=-1)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a beat-synchronised blockbuster promo video from JSON.")
    parser.add_argument("--config", required=True, type=Path, help="Path to storyboard JSON config")
    parser.add_argument("--media", type=Path, help="Prepared JPEG and MP4 directory. Omit to prepare storyboard sources.")
    parser.add_argument("--output", required=True, type=Path, help="Output MP4 file path")
    parser.add_argument("--excerpt", nargs=2, type=float, metavar=("START", "END"),
                        help="Render an interval in seconds on the original timeline")
    parser.add_argument("--score", choices=("original", "archive"), default="original",
                        help="Soundtrack preset (default: original)")
    parser.add_argument("--font-display", "--font", help="Display font file for mask and titles")
    parser.add_argument("--font-mono", help="Monospace font file for technical labels")
    parser.add_argument("--font-cjk", help="Font file covering the storyboard captions")
    args = parser.parse_args()

    cfg = load_config(args.config)
    timeline, entries = validate_storyboard(cfg)
    f_black, f_mono, f_cjk = storyboard_fonts(cfg, args)
    duration, bpm = timeline.duration, timeline.bpm
    total_frames = timeline.frames
    first, stop = (round(t * FPS) for t in args.excerpt) if args.excerpt else (0, total_frames)
    if not 0 <= first < stop <= total_frames:
        parser.error("--excerpt must lie within the film")
    # Clip playback counts frames since each cut. Preserve that state when seeking.
    playback_start = 0 if any(item.format == "mp4" for item in entries) else first
    video_seek = ["-ss", str((first - playback_start) / FPS)] if first > playback_start else []
    audio_window = ["-ss", str(first / FPS), "-t", str((stop - first) / FPS)] if args.excerpt else []
    accent = tuple(cfg.get("accent_rgb", [255, 107, 43]))

    output = args.output.resolve()
    media_dir = args.media
    config_dir = args.config.resolve().parent
    if media_dir is None:
        inputs = (config_dir / item["local_file"] for item in cfg["media"] if "local_file" in item)
    else:
        inputs = (media_dir / entry.filename for entry in entries)
    if any(path.resolve() == output for path in inputs):
        raise ValueError("--output cannot overwrite a storyboard media input.")

    if media_dir is None:
        media_tools(verify=False)
        output.parent.mkdir(parents=True, exist_ok=True)
        acquired = Path(tempfile.mkdtemp(prefix=output.stem + "-media-", dir=output.parent))
        try:
            prepare(cfg, acquired, config_dir)
        except BaseException:
            if acquired.is_dir() and not any(acquired.iterdir()):
                acquired.rmdir()
            raise
        media_dir = acquired
        print(f"[MEDIA] {acquired}", flush=True)
    scrim = build_scrim()
    slams = cfg["slams"]
    chapters = cfg["chapters"]
    stamps = cfg.get("climax_stamps", ["2026"])
    outro = cfg["outro"]
    outro_media_index = outro.get("media_index")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmpdir, ExitStack() as cleanup:
        shots = ShotPlayback(media_dir, entries, Path(tmpdir), total_frames)
        count = len(entries)
        wav_path = os.path.join(tmpdir, "score.wav")
        audio_options = []
        if args.score == "archive":
            from archive_score import synthesize_archive_audio

            synthesize_archive_audio(wav_path, duration, bpm, len(slams), len(chapters))
            audio_options = ["-af", "loudnorm=I=-15:TP=-3.3:LRA=10", "-ar", "44100"]
        else:
            synthesize_audio(wav_path, duration, bpm)

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
            *video_seek, "-i", "-", *audio_window, "-i", wav_path,
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            *audio_options, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
            os.path.join(tmpdir, "export.mp4"),
        ]
        proc = cleanup.enter_context(subprocess.Popen(cmd, stdin=subprocess.PIPE))

        for f in range(playback_start, stop):
            pulse = (f / FPS) / timeline.beat_sec
            beat = timeline.reference(pulse)
            if beat < 15.0:
                slot = int(pulse * 2.0)
                sub = (pulse * 2.0) % 1.0
                zoom = 1.06 + 0.14 * (1.0 - ease_out_expo(sub))
                plate = shots.sample(slot % count, (1, slot), f, zoom, 0.18 * math.sin(pulse))
                zt = clamp((beat - 11.8) / 3.2)
                if zt > 0.82:
                    frame = plate
                else:
                    enter = ease_out_expo(clamp(beat / 1.5))
                    kick = math.exp(-(pulse % 1.0) * 9.0) * 0.03
                    fsize = max(48, min(3800, int(198 * (0.91 + 0.09 * enter + kick) * (1.0 + ease_in_expo(zt) * 16.0))))
                    bg = Image.new("RGB", (W, H), IVORY)
                    mask = Image.new("L", (W, H), 0)
                    draw_centered(ImageDraw.Draw(mask), cfg["opening_word"], H // 2 - 14, get_font(f_black, fsize), 255)
                    frame = Image.composite(plate, bg, mask)
                    sub_a = clamp(min(beat / 1.2, (11.6 - beat) / 0.9))
                    if sub_a > 0.02:
                        c = tuple(int(IVORY[i] + (MUTED[i] - IVORY[i]) * sub_a) for i in range(3))
                        d = ImageDraw.Draw(frame)
                        draw_centered(d, cfg["opening_sub"], H // 2 + 148, get_font(f_cjk, 22), c)
                        d.text((54, 40), cfg["opening_tag"], font=get_font(f_mono, 15), fill=c)
            elif beat < 30.0:
                lb = beat - 15.0
                slam_beats = 15.0 / len(slams)
                s_idx = min(len(slams) - 1, int(lb / slam_beats))
                sl = slams[s_idx]
                flash_media_index = sl.get("flash_media_index")
                if flash_media_index is not None and slam_beats - (lb - s_idx * slam_beats) < 0.4:
                    frame = shots.sample(flash_media_index, (2, s_idx), f, 1.15)
                    proc.stdin.write(frame.tobytes())
                    continue
                bg = OBSIDIAN if sl.get("dark", True) else IVORY
                fg = WHITE if sl.get("dark", True) else OBSIDIAN
                frame = Image.new("RGB", (W, H), bg)
                d = ImageDraw.Draw(frame)
                punch = 1.0 + 0.15 * math.exp(-((pulse - timeline.beats[1]) % 1.0) * 10.0)
                draw_centered(d, sl["text"], H // 2 - 14, get_font(f_black, int(104 * punch)), fg)
                draw_centered(d, sl.get("sub", ""), H // 2 + 78, get_font(f_cjk, 24), accent if sl.get("dark", True) else MUTED)
            elif beat < 81.0:
                mb = beat - 30.0
                ch_len = 51.0 / len(chapters)
                ci = min(len(chapters) - 1, int(mb // ch_len))
                lbeat = mb - ci * ch_len
                ch = chapters[ci]
                attack = math.exp(-lbeat * 7.5)
                mid_k = math.exp(-max(0.0, lbeat - 4.0) * 9.0) if lbeat >= 4.0 else 0.0
                zoom = 1.04 + (lbeat / ch_len) * 0.14 + 0.20 * attack + (0.07 * mid_k if lbeat >= 4.0 else 0.0)
                pan_x = (1.0 if ci % 2 == 0 else -1.0) * (-0.34 + (lbeat / ch_len) * 0.68)
                img = shots.sample(ch["media_index"], (3, ci), f, zoom, pan_x)
                if lbeat < 0.20:
                    fw = (1.0 - lbeat / 0.20) * 0.70
                    arr = np.asarray(img, dtype=np.float32)
                    arr = arr * (1.0 - fw) + np.array([255.0, 225.0, 200.0], dtype=np.float32) * fw
                    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
                comp = Image.alpha_composite(img.convert("RGBA"), scrim)
                hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                od = ImageDraw.Draw(hud)
                bh = 40
                od.rectangle((0, 0, W, bh), fill=(8, 10, 14, 248))
                od.rectangle((0, H - bh, W, H), fill=(8, 10, 14, 248))
                prog = (ci + lbeat / ch_len) / len(chapters)
                od.rectangle((54, bh + 10, W - 54, bh + 12), fill=(255, 255, 255, 55))
                od.rectangle((54, bh + 10, int(54 + (W - 108) * prog), bh + 13), fill=(*accent, 240))
                tel = f"{ch.get('telemetry', '')}  |  {ci + 1:02d}/{len(chapters):02d}"
                tb = od.textbbox((0, 0), tel, font=get_font(f_mono, 14))
                od.text((W - 54 - (tb[2] - tb[0]), bh + 21), tel, font=get_font(f_mono, 14), fill=(255, 255, 255, 215))
                slide = int((1.0 - ease_out_expo(clamp(lbeat / 1.0))) * 64)
                od.text((W - 255 + slide if ci % 2 == 0 else 54 - slide, 96), f"{ci + 1:02d}", font=get_font(f_black, 172), fill=(255, 255, 255, 48))
                up = int((1.0 - ease_out_expo(clamp(lbeat / 0.85))) * 26)
                od.text((54, H - bh - 118 + up), ch["title_en"], font=get_font(f_black, 50), fill=(255, 255, 255, 252))
                od.text((56, H - bh - 54 + up), ch["title_zh"], font=get_font(f_cjk, 24), fill=(244, 243, 238, 222))
                if lbeat >= 4.0 and ch.get("badge"):
                    bp = ease_out_expo(clamp((lbeat - 4.0) / 0.6))
                    bt = f"  {ch['badge']}  "
                    bf = get_font(f_mono, 16)
                    bb = od.textbbox((0, 0), bt, font=bf)
                    bw, bh2 = bb[2] - bb[0] + 14, bb[3] - bb[1] + 12
                    bx, by = W - 54 - bw, H - bh - 92 + int((1.0 - bp) * 18)
                    od.rounded_rectangle((bx, by, bx + bw, by + bh2), radius=6, fill=(*accent, int(240 * bp)))
                    od.text((bx + 7, by + 5), bt, font=bf, fill=(*WHITE, int(255 * bp)))
                frame = Image.alpha_composite(comp, hud).convert("RGB")
            elif beat < 102.0:
                lb = beat - 81.0
                if lb >= 20.55:
                    frame = Image.new("RGB", (W, H), OBSIDIAN)
                else:
                    local_pulse = pulse - timeline.beats[3]
                    change = timeline.cue(91) - timeline.beats[3]
                    phase = 2.0 * min(local_pulse, change) + 3.8 * max(0.0, local_pulse - change)
                    slot = int(phase)
                    zoom = 1.12 + 0.16 * (1.0 - (phase % 1.0))
                    img = shots.sample(slot % count, (4, slot), f, zoom, 0.25 * math.sin(phase))
                    comp = Image.alpha_composite(img.convert("RGBA"), scrim)
                    hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    draw_centered(ImageDraw.Draw(hud), stamps[int(phase) % len(stamps)], H // 2, get_font(f_black, 114), (255, 255, 255, 245))
                    frame = Image.alpha_composite(comp, hud).convert("RGB")
            else:
                lb = beat - 102.0
                if outro_media_index is None:
                    rotation = (pulse - timeline.beats[4]) * 0.65
                    slot = int(rotation)
                    v_img = shots.sample(slot % count, (5, slot), f, 1.05 + 0.08 * (rotation % 1.0))
                else:
                    v_img = shots.sample(outro_media_index, (5, 0), f, 1.04 + 0.10 * clamp(lb / 26.0))
                c = ease_out_expo(clamp(lb / 2.4))
                frame = Image.new("RGB", (W, H), IVORY)
                cw, ch_px, rad = int(W + (590 - W) * c), int(H + (182 - H) * c), int(91 * c)
                x0, y0 = (W - cw) // 2, (H - ch_px) // 2
                if c > 0.15:
                    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x0 + cw, y0 + ch_px + 14), radius=rad, fill=(9, 11, 14, int(52 * c)))
                    frame = Image.alpha_composite(frame.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(20))).convert("RGB")
                mask = Image.new("L", (cw, ch_px), 0)
                ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch_px - 1), radius=rad, fill=255)
                frame.paste(ImageOps.fit(v_img, (cw, ch_px), Image.Resampling.BILINEAR), (x0, y0), mask)
                tp = ease_out_expo(clamp((lb - 1.5) / 2.2))
                if tp > 0.01:
                    d = ImageDraw.Draw(frame)
                    c_ink = tuple(int(IVORY[i] + (OBSIDIAN[i] - IVORY[i]) * tp) for i in range(3))
                    dy = int((1.0 - tp) * 20)
                    draw_centered(d, outro["headline"], y0 - 76 + dy, get_font(f_black, 52), c_ink)
                    draw_centered(d, outro["brand"], y0 + ch_px + 58 - dy // 2, get_font(f_cjk, 24), c_ink)

            proc.stdin.write(frame.tobytes())

        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg encoding failed")
        os.replace(os.path.join(tmpdir, "export.mp4"), output)
        print(f"[DONE] Rendered {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, RuntimeError, OverflowError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Render failed: {exc}") from None
