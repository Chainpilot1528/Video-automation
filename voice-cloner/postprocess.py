"""Optional post-filter that makes a clone sound softer and closer to a breathy reference.

XTTS output tends to be crisper than a raspy/soft source, with digital silence in
the gaps and peaks at full scale. soften() fixes those three things.
"""
from __future__ import annotations

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

NOISE_FLOOR_RANGE = (0.0005, 0.01)  # linear amplitude clamp for the added breath noise
PEAK = 0.89  # -1 dBFS


def _reference_floor(ref_path: str, sr: int) -> float:
    """Level of the reference's quietest frames, i.e. its own background breath/noise."""
    y, _ = librosa.load(ref_path, sr=sr)
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
    return float(np.clip(np.percentile(rms, 3), *NOISE_FLOOR_RANGE))


def soften(in_path: str, out_path: str, ref_path: str | None = None, strength: float = 1.0, noise_floor: bool = False) -> None:
    """strength 1.0 is the default softening; 2.0 is roughly twice as dark."""
    y, sr = sf.read(in_path, dtype="float32")
    if y.ndim > 1:
        y = y.mean(axis=1)

    # Cut the 1.5-5 kHz presence band, with smooth edges, to restore the darker tone,
    # plus a shelf above 4 kHz that tames sibilance and hiss (harshness lives there).
    spec = librosa.stft(y)
    freqs = librosa.fft_frequencies(sr=sr)
    w = np.interp(freqs, [0, 1000, 1500, 5000, 6000, sr / 2], [0, 0, 1, 1, 0, 0])
    shelf = np.interp(freqs, [0, 3500, 6500, sr / 2], [0, 0, 1, 1])
    gain_db = -strength * (6.0 * w + 4.0 * shelf)
    y = librosa.istft(spec * (10 ** (gain_db / 20))[:, None], length=len(y))

    # Optionally add a faint low-passed noise floor so gaps are not digital silence.
    # Off by default: a clean result has silent gaps.
    level = _reference_floor(ref_path, sr) if ref_path else 0.002
    noise = np.random.default_rng(0).standard_normal(len(y)).astype("float32")
    noise = sosfilt(butter(2, 3000, fs=sr, output="sos"), noise)
    if noise_floor:
        y = y + noise / (np.abs(noise).std() + 1e-9) * level

    # Normalise the peak to -1 dBFS to avoid clipping.
    y = y * (PEAK / max(np.abs(y).max(), 1e-9))
    sf.write(out_path, y, sr, subtype="PCM_16")


def add_reverb(in_path: str, out_path: str, wet: float = 0.25, decay: float = 1.2) -> None:
    """Room-style reverb. wet is the 0-1 wet/dry mix; decay is the tail length (RT60) in seconds."""
    y, sr = sf.read(in_path, dtype="float32")
    if y.ndim > 1:
        y = y.mean(axis=1)

    # Synthetic impulse response: decaying noise, darkened so the tail is warm, with a short pre-delay.
    rng = np.random.default_rng(1)
    n = int(sr * decay)
    t = np.arange(n) / sr
    ir = rng.standard_normal(n).astype("float32") * np.exp(-6.9 * t / decay)
    ir = sosfilt(butter(2, 3500, fs=sr, output="sos"), ir)
    ir = np.concatenate([np.zeros(int(0.02 * sr), dtype="float32"), ir])
    ir /= np.sqrt((ir**2).sum()) + 1e-9

    dry = np.concatenate([y, np.zeros(len(ir), dtype="float32")])  # leave room for the tail
    tail = fftconvolve(dry, ir)[: len(dry)]
    out = (1 - wet) * dry + wet * tail
    out *= PEAK / max(np.abs(out).max(), 1e-9)
    sf.write(out_path, out, sr, subtype="PCM_16")
