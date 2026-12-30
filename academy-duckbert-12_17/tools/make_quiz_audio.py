#!/usr/bin/env python3
"""Instructor-side: synthesise the slide-timer sounds into slides/assets/.

    quiz_countdown.ogg   60 s of original thinking music, 32 bars at 128 BPM. The slides
                         start part-way in so it ends on zero: a 30 s countdown hears
                         the second half, which builds from sparse to a snare roll.
    quiz_cymbal.ogg      the crash for "time's up"

Everything is generated from the code below (no samples, nobody else's tune), so the
files are free to ship with the course. Needs only Python and ffmpeg.

Usage (from the repo root):
    python3 tools/make_quiz_audio.py
"""

import math
import random
import subprocess
import sys
import tempfile
import wave
from array import array
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "slides" / "assets"

SR = 44100
BEAT = 60 / 128          # seconds
BAR = 4 * BEAT
# one entry per 4 bars (7.5 s): 0 sparse, 1 tune, 2 busier, 3 build
SECTIONS = [0, 1, 1, 2,   # first 30 s: only heard by countdowns longer than 30 s
            0, 1, 2, 3]   # last 30 s
BARS = 4 * len(SECTIONS)

rng = random.Random(7)   # same sound every run


def hz(note):
    """MIDI note number to frequency (69 = A4)."""
    return 440.0 * 2 ** ((note - 69) / 12)


def add(mix, at, sound, gain):
    """Mix `sound` in at `at` seconds; anything past the end of `mix` is dropped."""
    start = round(at * SR)
    for i in range(min(len(sound), len(mix) - start)):
        mix[start + i] += sound[i] * gain


def tone(seconds, f0, f1, decay, harmonics=((1, 1.0),), attack=0.003):
    """Decaying tone whose pitch glides from f0 to f1."""
    n = int(seconds * SR)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SR
        f = f1 + (f0 - f1) * math.exp(-t / 0.03)
        phase += 2 * math.pi * f / SR
        env = min(1.0, t / attack) * math.exp(-t / decay) * min(1.0, (seconds - t) / 0.005)
        out[i] = env * sum(a * math.sin(k * phase) for k, a in harmonics)
    return out


def noise(seconds, decay, low, high, attack=0.001):
    """Decaying noise burst, roughly band-limited between `low` and `high` Hz."""
    n = int(seconds * SR)
    a_low = math.exp(-2 * math.pi * low / SR)
    a_high = math.exp(-2 * math.pi * high / SR)
    out = [0.0] * n
    slow = fast = 0.0
    for i in range(n):
        t = i / SR
        x = rng.uniform(-1, 1)
        fast = (1 - a_high) * x + a_high * fast       # low-pass at `high`
        slow = (1 - a_low) * fast + a_low * slow      # what lies below `low`
        env = min(1.0, t / attack) * math.exp(-t / decay) * min(1.0, (seconds - t) / 0.005)
        out[i] = env * (fast - slow)
    return out


def countdown():
    mix = [0.0] * round(BARS * BAR * SR)

    kick = tone(0.25, 140, 48, 0.09)
    clap = noise(0.18, 0.05, 900, 6000)
    hat = noise(0.08, 0.018, 7000, 18000)
    tick = tone(0.06, 1900, 1900, 0.012)
    tock = tone(0.06, 1300, 1300, 0.014)

    # A minor: Am, F, Dm, E - (bass root, eight melody slots, None = rest)
    chords = [
        (45, [69, None, 72, 76, None, 72, 69, None]),
        (41, [65, None, 69, 72, None, 69, 65, None]),
        (38, [62, None, 65, 69, None, 74, 72, 69]),
        (40, [64, None, 68, 71, None, 74, 71, 68]),
    ]
    bass_line = [0, None, 12, 0, None, 0, 12, None]   # semitones above the root, in eighths

    for bar in range(BARS):
        t0 = bar * BAR
        section = SECTIONS[bar // 4]
        root, tune = chords[bar % 4]

        for beat in range(4):
            t = t0 + beat * BEAT
            add(mix, t, kick, 0.55)
            add(mix, t, tick if beat % 2 == 0 else tock, 0.22)
            add(mix, t + BEAT / 2, hat, 0.5)
            if section >= 2:
                add(mix, t + BEAT / 4, hat, 0.25)
                add(mix, t + 3 * BEAT / 4, hat, 0.25)
            if section >= 1 and beat % 2 == 1:
                add(mix, t, clap, 0.7)

        for slot in range(8):
            t = t0 + slot * BEAT / 2
            if bass_line[slot] is not None:
                f = hz(root + bass_line[slot])
                add(mix, t, tone(0.2, f, f, 0.12, ((1, 1.0), (2, 0.35), (3, 0.2))), 0.32)
            if section >= 1 and tune[slot] is not None:
                f = hz(tune[slot] + (12 if section == 3 else 0))
                add(mix, t, tone(0.35, f, f, 0.11, ((1, 1.0), (4, 0.25))), 0.26)

    # the last two bars tighten up: a snare roll that doubles its speed, and a rising whistle
    roll_start = (BARS - 2) * BAR
    hits = [roll_start + i * BEAT / 2 for i in range(8)]
    hits += [roll_start + BAR + i * BEAT / 4 for i in range(16)]
    for i, t in enumerate(hits):
        add(mix, t, clap, 0.25 + 0.65 * i / len(hits))

    n = int(2 * BAR * SR)
    phase = 0.0
    riser = [0.0] * n
    for i in range(n):
        p = i / n
        phase += 2 * math.pi * hz(69 + 24 * p) / SR
        riser[i] = math.sin(phase) * p * p * min(1.0, (n - i) / (0.01 * SR))
    add(mix, roll_start, riser, 0.18)

    return mix


def cymbal():
    mix = [0.0] * int(2.8 * SR)
    add(mix, 0, noise(2.8, 0.65, 4000, 16000), 1.0)           # shimmer
    add(mix, 0, noise(0.8, 0.14, 700, 7000), 0.8)             # stick hit
    for f in (3140, 4270, 5390, 6810, 8230, 9470):            # inharmonic ring
        add(mix, 0, tone(2.4, f * 1.01, f, 0.5), 0.04)
    add(mix, 0, tone(1.2, 160, 55, 0.3), 0.9)                 # low boom underneath
    fade = int(0.4 * SR)
    for i in range(fade):
        mix[len(mix) - fade + i] *= 1 - i / fade
    return mix


def write_ogg(mix, name, peak):
    """Normalise to `peak` (0..1) and encode as Ogg Vorbis, which loops without a gap."""
    scale = peak * 32767 / max(abs(v) for v in mix)
    pcm = array("h", (round(v * scale) for v in mix))
    if sys.byteorder == "big":
        pcm.byteswap()
    out = ASSETS / name
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "sound.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
             "-c:a", "libvorbis", "-q:a", "4",
             "-fflags", "+bitexact", "-flags:a", "+bitexact", str(out)],
            check=True,
        )
    print(f"{out.relative_to(ASSETS.parent.parent)}  {len(mix) / SR:.1f} s  {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    # the music sits well under the crash, so the ending lands
    write_ogg(countdown(), "quiz_countdown.ogg", 0.55)
    write_ogg(cymbal(), "quiz_cymbal.ogg", 0.95)
