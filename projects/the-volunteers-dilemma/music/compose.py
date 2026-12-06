"""Original music beds for the channel, composed in code (additive/FM synthesis, no samples, no third-party audio),
so they are fully owned and can't match Content ID.

    voice-cloner/.venv/bin/python projects/.../music/compose.py [seconds] [piano strings glass pulse]

Writes bed-<name>.wav next to this file (48 kHz stereo) for the named beds (default: all four). Copied from
"You Might Not Be Who You Think You Are"; "Everyone Wants It Done. Nobody Wants to Do It." uses "pulse"
(owner picked it from samples 2026-12-04), composed full length (573 s) so the bed never loops.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 90.0
OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(7)
N = int(DUR * SR)
t = np.arange(N) / SR


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# A natural minor, i - VI - III - VII (Am, F, C, G): slow and unresolved, voiced low
PROG = [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [36, 43, 48, 52, 55], [43, 50, 55, 59, 62]]
# D minor for the strings: i - VI - III - VII (Dm, Bb, F, C)
PROG_D = [[38, 45, 50, 53, 57], [34, 41, 46, 50, 53], [41, 48, 53, 57, 60], [36, 43, 48, 52, 55]]


def reverb(x, seconds=3.2, mix=0.35, seed=1):
    """Convolution with a decaying-noise impulse (a large dark room), stereo out."""
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    env = np.exp(-np.arange(n) / SR * (6.9 / seconds))
    out = []
    for ch in range(2):
        ir = r.standard_normal(n) * env
        ir = np.convolve(ir, np.ones(24) / 24, mode="same")      # darken
        ir /= np.sqrt((ir ** 2).sum())
        L = len(x) + n
        size = 1 << (L - 1).bit_length()
        wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
        out.append((1 - mix) * x + mix * wet)
    return np.stack(out, axis=1)


def envelope(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    e[:a] = np.linspace(0, 1, a) if a else 1
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def piano_note(f, length, vel=0.5):
    n = int(length * SR)
    tt = np.arange(n) / SR
    tone = np.zeros(n)
    for k, (amp, dec) in enumerate([(1, 1.6), (0.45, 2.4), (0.22, 3.2), (0.12, 4.5), (0.06, 6.0)], start=1):
        fk = f * k * (1 + 0.0004 * k * k)                       # slight stretch, like a real string
        tone += amp * np.exp(-tt * dec) * np.sin(2 * np.pi * fk * tt)
    hammer = np.exp(-tt * 80) * rng.standard_normal(n) * 0.006   # a faint felt touch, no click
    return vel * (tone + hammer) * envelope(n, 0.012, 0.3)


def pad_layer(prog, seconds_per_chord, level=0.05, detune=0.004, bright=1.0):
    x = np.zeros(N)
    step = int(seconds_per_chord * SR)
    for i, start in enumerate(range(0, N, step)):
        chord = prog[i % len(prog)]
        n = min(step + int(2 * SR), N - start)
        tt = np.arange(n) / SR
        seg = np.zeros(n)
        for m in chord:
            for d in (-detune, detune):
                seg += np.sin(2 * np.pi * hz(m) * (1 + d) * tt) + 0.3 * bright * np.sin(2 * np.pi * 2 * hz(m) * (1 + d) * tt)
        seg *= envelope(n, 2.0, 2.0) * level / len(chord)
        x[start:start + n] += seg
    return x


def piano():
    x = pad_layer(PROG, 8.0, level=0.035)
    beat = 8.0 / 6                                              # six notes per chord
    k = 0
    for i, start_s in enumerate(np.arange(0, DUR - 6, 8.0)):
        chord = PROG[i % len(PROG)]
        pattern = [chord[0] + 12, chord[2] + 12, chord[3] + 12, chord[4] + 12, chord[3] + 12, chord[2] + 12]
        for j, m in enumerate(pattern):
            if rng.random() < 0.18:                             # leave a few gaps: sparse, not busy
                continue
            s = int((start_s + j * beat + rng.uniform(-0.03, 0.03)) * SR)
            note = piano_note(hz(m), 4.5, vel=0.20 + 0.06 * rng.random())
            e = min(s + len(note), N)
            x[s:e] += note[: e - s]
            k += 1
    return reverb(x, 3.5, 0.4)


def strings():
    x = np.zeros(N)
    step = int(9.0 * SR)
    for i, start in enumerate(range(0, N, step)):
        chord = PROG_D[i % len(PROG_D)]
        n = min(step + int(3 * SR), N - start)
        tt = np.arange(n) / SR
        seg = np.zeros(n)
        for m in chord[:4]:
            vib = 1 + 0.003 * np.sin(2 * np.pi * 5.0 * tt + rng.random() * 6)
            phase = 2 * np.pi * np.cumsum(hz(m) * vib) / SR
            saw = sum(np.sin(k * phase) / k for k in range(1, 9))  # band-limited saw: a bowed tone
            seg += saw
        swell = np.sin(np.pi * np.clip(tt / (n / SR), 0, 1)) ** 1.5  # rise and fall across the chord
        seg *= swell * 0.06 / 4
        k = np.ones(40) / 40
        x[start:start + n] += np.convolve(seg, k, mode="same")   # soften the edge
    return reverb(x, 4.0, 0.45, seed=2)


def glass():
    drone = 0.05 * (np.sin(2 * np.pi * hz(33) * t) + 0.5 * np.sin(2 * np.pi * hz(40) * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 11))
    x = drone + pad_layer(PROG, 12.0, level=0.02, bright=0.3)
    scale = [69, 72, 74, 76, 79, 81, 84]                        # A minor pentatonic, high
    s_t = 1.5
    while s_t < DUR - 5:
        m = scale[rng.integers(len(scale))]
        n = int(5 * SR)
        tt = np.arange(n) / SR
        f = hz(m)
        bell = np.sin(2 * np.pi * f * tt + 1.8 * np.exp(-tt * 3) * np.sin(2 * np.pi * f * 3.5 * tt))  # FM bell
        bell *= np.exp(-tt * 1.1) * 0.06 * np.minimum(tt / 0.015, 1)   # 15 ms attack: no click
        s = int(s_t * SR)
        e = min(s + n, N)
        x[s:e] += bell[: e - s]
        s_t += rng.choice([1.5, 2.25, 3.0, 4.5])
    return reverb(x, 4.5, 0.5, seed=3)


def pulse():
    x = pad_layer(PROG, 16.0, level=0.06, detune=0.003, bright=0.6)
    tt = t % 4.0                                                 # heartbeat every 4 s: two soft thumps
    thump = (np.exp(-tt * 9) * np.sin(2 * np.pi * 52 * t) + 0.6 * np.exp(-np.clip(tt - 0.32, 0, None) * 9)
             * (tt > 0.32) * np.sin(2 * np.pi * 50 * t))
    air = np.convolve(rng.standard_normal(N), np.ones(60) / 60, mode="same") * 0.01 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 9))
    return reverb(x + 0.08 * thump + air, 3.0, 0.3, seed=4)


def finish(y, name):
    fade = int(3 * SR)
    y[:fade] *= np.linspace(0, 1, fade)[:, None]
    y[-fade:] *= np.linspace(1, 0, fade)[:, None]
    rms = np.sqrt((y ** 2).mean())
    y *= 10 ** (-26 / 20) / rms                                 # then levelled to -24 LUFS, like the existing pad
    y /= max(1.0, np.abs(y).max() / 0.7)
    sf.write(OUT / f"bed-{name}.wav", y.astype(np.float32), SR, subtype="PCM_16")
    print("wrote", name)


WANT = set(sys.argv[2:]) or {"piano", "strings", "glass", "pulse"}
for name, fn in [("piano", piano), ("strings", strings), ("glass", glass), ("pulse", pulse)]:
    if name in WANT:
        finish(fn(), name)
