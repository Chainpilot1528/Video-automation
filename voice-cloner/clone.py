#!/usr/bin/env python3
"""Local voice cloner built on Coqui XTTS v2.

Give it a few seconds of clean reference audio of a voice you have the right
to use, plus some text, and it speaks the text in that voice.

    python clone.py --ref my_voice.wav --text "Hello there." --out hello.wav
    python clone.py --ref my_voice.wav --text-file script.txt --out narration.wav
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

MODEL = "tts_models/multilingual/multi-dataset/xtts_v2"


VOICES_DIR = Path(__file__).resolve().parent / "voices"
AUDIO_EXTS = {".wav", ".mp3", ".flac", ".m4a", ".ogg"}


def list_voices() -> list[str]:
    return sorted(d.name for d in VOICES_DIR.iterdir() if d.is_dir()) if VOICES_DIR.is_dir() else []


def saved_voice_files(name: str) -> list[Path]:
    d = VOICES_DIR / name.lower()  # voice folders are lowercase
    return sorted(f for f in d.iterdir() if f.suffix.lower() in AUDIO_EXTS) if d.is_dir() else []


def pick_device() -> str:
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def load_model(device: str | None = None):
    from TTS.api import TTS

    import torch

    device = device or pick_device()
    print(f"Loading {MODEL} on {device} (first run downloads ~2 GB)...")

    # The XTTS checkpoint holds a config object that torch 2.2's weights_only
    # unpickler rejects (add_safe_globals only exists from torch 2.4). The file
    # is Coqui's official release, so allow full unpickling while loading it.
    real_load = torch.load

    def trusted_load(*a, **kw):
        kw["weights_only"] = False
        return real_load(*a, **kw)

    torch.load = trusted_load
    try:
        # XTTS is unreliable on MPS for some ops; fall back to CPU if loading there fails.
        try:
            return TTS(MODEL).to(device)
        except Exception:
            if device == "cpu":
                raise
            print(f"{device} failed, falling back to cpu")
            return TTS(MODEL).to("cpu")
    finally:
        torch.load = real_load


def synthesize_to_file(tts, text: str, refs: list[str], lang: str, out: str, temperature: float, speed: float) -> None:
    # TTS.tts()/tts_to_file() accept `speed` but drop it for XTTS, so call the synthesizer directly.
    wav = tts.synthesizer.tts(
        text=text,
        speaker_name=None,  # the default "" is looked up as a stored speaker and fails
        language_name=lang,
        speaker_wav=refs,
        split_sentences=True,
        temperature=temperature,
        speed=speed,
    )
    tts.synthesizer.save_wav(wav=wav, path=out)


def main() -> int:
    p = argparse.ArgumentParser(description="Clone a voice from a short reference clip.")
    p.add_argument("--ref", nargs="+", help="reference audio file(s), 6-30 s of clean speech")
    p.add_argument("--voice", help="use a saved voice by name (see voices/), instead of --ref")
    p.add_argument("--save-voice", metavar="NAME", help="save the --ref file(s) as a named voice for later use with --voice")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="text to speak")
    src.add_argument("--text-file", help="path to a UTF-8 text file to speak")
    p.add_argument("--out", default="output.wav", help="output .wav path (default: output.wav)")
    p.add_argument("--lang", default="en", help="language code, e.g. en, es, fr, hi (default: en)")
    p.add_argument("--device", choices=["cuda", "mps", "cpu"], help="override auto-detected device")
    p.add_argument("--soften", action="store_true", help="post-filter: darker tone, breath noise floor, no clipping")
    p.add_argument("--soften-strength", type=float, default=2.0, help="how dark --soften goes (default 2.0; 1.0 is lighter)")
    p.add_argument("--temperature", type=float, default=0.4, help="sampling temperature (default 0.4; XTTS's own default is 0.65, lower is steadier)")
    p.add_argument("--speed", type=float, default=1.0, help="speaking speed (default 1.0; 0.85 is slower but adds distortion)")
    p.add_argument("--breath", action="store_true", help="with --soften, add a faint breath-like noise floor in the gaps (default: clean)")
    p.add_argument("--reverb", type=float, default=0.0, help="reverb wet mix 0-1 (default 0 = off; try 0.25)")
    p.add_argument("--reverb-decay", type=float, default=1.2, help="reverb tail length in seconds (default 1.2)")
    args = p.parse_args()

    if args.voice:
        refs = saved_voice_files(args.voice)
        if not refs:
            print(f"No saved voice '{args.voice}'. Saved voices: {', '.join(list_voices()) or 'none'}", file=sys.stderr)
            return 1
    elif args.ref:
        refs = [Path(r).expanduser() for r in args.ref]
    else:
        print("Give --ref <audio file> or --voice <saved name>.", file=sys.stderr)
        return 1
    missing = [str(r) for r in refs if not r.is_file()]
    if missing:
        print(f"Reference audio not found: {', '.join(missing)}", file=sys.stderr)
        return 1

    if args.save_voice:
        dest = VOICES_DIR / args.save_voice
        dest.mkdir(parents=True, exist_ok=True)
        for r in refs:
            shutil.copy2(r, dest / r.name)
        print(f"Saved voice '{args.save_voice}' to {dest}")

    text = args.text if args.text is not None else Path(args.text_file).expanduser().read_text(encoding="utf-8")
    text = text.strip()
    if not text:
        print("No text to speak.", file=sys.stderr)
        return 1

    try:
        from TTS.api import TTS
    except ImportError:
        print("Missing dependency. Run: pip install -r requirements.txt", file=sys.stderr)
        return 1

    tts = load_model(args.device)

    out = Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    synthesize_to_file(tts, text, [str(r) for r in refs], args.lang, str(out), args.temperature, args.speed)
    if args.soften:
        from postprocess import soften

        soften(str(out), str(out), ref_path=str(refs[0]), strength=args.soften_strength, noise_floor=args.breath)
    if args.reverb > 0:
        from postprocess import add_reverb

        add_reverb(str(out), str(out), wet=args.reverb, decay=args.reverb_decay)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
