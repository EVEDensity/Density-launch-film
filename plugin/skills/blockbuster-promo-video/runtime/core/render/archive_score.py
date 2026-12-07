"""Generate the optional Archive score for the Blockbuster Promo Video renderer."""

import math
import wave

import numpy as np


from storyboard import Timeline


SAMPLE_RATE = 44_100
OPENING_MOTIF = (74, 69, 77, 76)


def _clock(seconds: float) -> np.ndarray:
    return np.arange(max(2, round(SAMPLE_RATE * seconds)), dtype=np.float32) / SAMPLE_RATE


def _pitch(note: int) -> float:
    return 440 * 2 ** ((note - 69) / 12)


def _osc(frequency: float, time: np.ndarray) -> np.ndarray:
    return np.sin(2 * np.pi * frequency * time)


def _fade(time: np.ndarray, attack: float, release: float) -> np.ndarray:
    return np.minimum(np.clip(time / attack, 0, 1), np.clip((time[-1] - time) / release, 0, 1))


def _kick(decay: float) -> np.ndarray:
    time = _clock(0.32)
    phase = 2 * np.pi * (44 * time + 3.1 * (1 - np.exp(-43 * time)))
    click = 0.12 * _osc(1310, time) * np.exp(-175 * time)
    return (np.sin(phase) * np.exp(-decay * time) + click) * _fade(time, 0.003, 0.05)


def _noise(rng: np.random.Generator, count: int, width: int) -> np.ndarray:
    width = min(width, count)
    samples = rng.standard_normal(count).astype(np.float32)
    average = np.ones(width, dtype=np.float32) / width
    return np.convolve(samples, average, mode="same") * np.sqrt(width)


def _pluck(note: int) -> np.ndarray:
    time = _clock(1.65)
    freq = _pitch(note)
    tone = _osc(freq, time) + 0.27 * _osc(freq * 2.02, time) * np.exp(-4 * time)
    tone += 0.13 * _osc(freq * 3.8, time) * np.exp(-12 * time)
    return tone * np.exp(-2.45 * time) * _fade(time, 0.012, 0.12)


def synthesize_archive_audio(wav_path: str, duration: float, bpm: float, title_count: int, chapter_count: int) -> None:
    timeline = Timeline(duration, bpm)
    beat_sec = timeline.beat_sec
    rng = np.random.default_rng(128)
    mix = np.zeros((int(SAMPLE_RATE * duration), 2), dtype=np.float32)

    def place_at(beat: float, samples: np.ndarray, gain: float = 1.0, pan: float = 0.0) -> None:
        start = round(beat * beat_sec * SAMPLE_RATE)
        count = min(len(samples), len(mix) - start)
        if count > 0:
            angle = (1 + pan) * np.pi / 4
            stereo = np.array([np.cos(angle), np.sin(angle)])
            mix[start:start + count] += samples[:count, None] * stereo * gain

    def place(reference, samples, gain=1.0, pan=0.0):
        place_at(timeline.cue(reference), samples, gain, pan)

    def motif(start: float, notes: tuple[int, ...], spacing: float = 1.0, volume: float = 0.11) -> None:
        for offset, note, pan in zip((0, 1.5, 3, 4), notes, (-0.32, 0.28, -0.20, 0.34)):
            signal = _pluck(note)
            beat = start + offset * spacing
            place(beat, signal, volume, pan)
            place(beat + 0.75, signal, volume * 0.25, -pan)
            place(beat + 1.5, signal, volume * 0.11, pan)

    def chord(start: float, length: float, notes: tuple[int, ...], volume: float, release: float = 1.1) -> None:
        seconds = (min(timeline.beats[-1], timeline.cue(start + length)) - timeline.cue(start)) * beat_sec
        if seconds <= 0:
            return
        time = _clock(seconds)
        envelope = _fade(time, 0.55, release)
        for index, (note, pan) in enumerate(zip(notes, (-0.65, 0.43, -0.26, 0.58))):
            freq = _pitch(note)
            detune = 0.51 * _osc(freq * 0.999, time) + 0.49 * _osc(freq * 1.002, time)
            body = detune * (0.88 + 0.12 * _osc(0.34 + 0.08 * index, time)) + 0.12 * _osc(freq * 2, time)
            place(start, body * envelope, volume, pan)

    low, soft = _kick(11), _kick(15)
    time = _clock(0.16)
    hat = (_noise(rng, len(time), 4) + 0.2 * _osc(2840, time)) * np.exp(-39 * time) * _fade(time, 0.003, 0.025)
    time = _clock(0.38)
    body = _osc(173, time) * np.exp(-16 * time) + 0.37 * _osc(743, time) * np.exp(-34 * time)
    snap = (0.48 * _noise(rng, len(time), 19) + 0.52 * body) * np.exp(-10 * time) * _fade(time, 0.004, 0.07)

    # Tape clicks and four notes introduce the setting before the title cards.
    intro = _clock(5)
    texture = 0.06 * _noise(rng, len(intro), 100) + 0.12 * _osc(53, intro)
    place(0, texture * _fade(intro, 0.15, 2.15), 0.55)
    place(0, snap, 0.31, -0.25)
    place(0.14, snap, 0.11, 0.30)
    chord(0, 15.8, (38, 57, 62, 64), 0.046, 1.4)
    motif(1, OPENING_MOTIF, volume=0.16)
    for beat in range(4, math.ceil(timeline.beats[1]), 4):
        place_at(beat, soft, 0.33)
        place_at(beat + 0.5, hat, 0.065, 0.3)

    # Match the renderer's equal subdivisions of the title and chapter acts.
    title_beats = 15 / max(1, title_count)
    title_scale = title_beats / 3.75
    for index in range(title_count):
        beat = 15 + index * title_beats
        sign = (-1) ** index
        place(beat, low, 0.54)
        place(beat, snap, 0.28, sign * 0.24)
        place(beat + 1.5 * title_scale, hat, 0.13, sign * -0.42)
        place(beat + 2.25 * title_scale, soft, 0.24)
        place(beat + 2.75 * title_scale, _pluck(62 + index % 4), 0.095, sign * 0.4)

    chapter_beats = 51 / max(1, chapter_count)
    chapter_scale = chapter_beats / 8.5
    progression = ((38, 53, 57, 64), (34, 53, 57, 60), (41, 57, 60, 64),
                   (36, 55, 60, 62), (34, 53, 57, 62), (33, 52, 55, 61))
    for index in range(chapter_count):
        start = 30 + index * chapter_beats
        phrase = index % len(progression)
        chord(start, chapter_beats + 0.9, progression[phrase], 0.077 if phrase < 4 else 0.086)
        place(start, low, (0.57, 0.70, 0.48, 0.65, 0.74, 0.78)[phrase])
        place(start + 4 * chapter_scale, soft, 0.34)
        notes = OPENING_MOTIF if index % 2 == 0 else (72, 69, 76, 74)
        motif(start + chapter_scale, notes, spacing=chapter_scale, volume=0.073)
        if phrase == 2:
            continue
        for offset in (1.5, 3.5, 5, 6.5, 7.5):
            pan = (-1) ** int(offset) * 0.5
            place(start + offset * chapter_scale, hat, 0.09 if phrase < 3 else 0.15, pan)
        place(start + 2 * chapter_scale, snap, 0.19)
        place(start + 6 * chapter_scale, snap, 0.24 if phrase >= 3 else 0.17)

    # Build into the production blackout, then return to the opening motif.
    if duration > timeline.cue(81) * beat_sec:
        riser_seconds = (timeline.cue(101.52) - timeline.cue(81)) * beat_sec
        riser = _clock(min(riser_seconds, duration - timeline.cue(81) * beat_sec))
        last_sample = np.float32(max(1, round(SAMPLE_RATE * riser_seconds) - 1)) / SAMPLE_RATE
        progress = riser / last_sample
        sweep = 0.075 * _noise(rng, len(riser), 36) + 0.14 * _osc(59, riser)
        sweep += 0.14 * np.sin(2 * np.pi * (80 * riser + 9 * riser ** 2))
        place(81, sweep * progress ** 2, 0.82)
    for beat in range(math.ceil(timeline.beats[3]), math.ceil(timeline.beats[4])):
        progress_beat = timeline.reference(beat)
        density = 2 if progress_beat < 89 else (4 if progress_beat < 96 else 8)
        if beat % 2 or progress_beat >= 96:
            place_at(beat, low, 0.43 + (progress_beat - 81) * 0.014)
        for tick in range(density):
            velocity = (0.25 if tick % 2 == 0 else 0.13) * (0.8 + (progress_beat - 81) * 0.024)
            place_at(beat + tick / density, snap if tick % 2 == 0 else hat, velocity, (-1) ** tick * 0.22)

    place(102, low, 0.74)
    chord(102, 15, (38, 53, 57, 64), 0.098, 2.35)
    chord(114, 128 - 114, (38, 57, 62, 65), 0.080, 2.45)
    motif(103.5, OPENING_MOTIF, 1.1, 0.153)
    motif(115, (74, 69, 76, 74), 1.25, 0.116)
    blackout = round(timeline.cue(101.55) * beat_sec * SAMPLE_RATE)
    drop = round(timeline.cue(102) * beat_sec * SAMPLE_RATE)
    mix[blackout:drop] = 0
    tail = min(len(mix), round(1.30 * SAMPLE_RATE))
    if tail:
        mix[-tail:] *= np.linspace(1, 0, tail, dtype=np.float32)[:, None] ** 2
    pcm = (np.tanh(mix * 1.17) * 32767).astype("<i2")
    with wave.open(wav_path, "wb") as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        output.writeframes(pcm.tobytes())
