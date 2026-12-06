# Voice Cloner

A small local tool that speaks any text in a voice cloned from a short reference clip, using [Coqui XTTS v2](https://github.com/idiap/coqui-ai-TTS). Everything runs on your machine.

**Use only voices you own or have explicit permission to clone.**

## Setup

```bash
cd voice-cloner
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

Python 3.12 is required (3.13+ is unsupported by PyTorch/Coqui). With plain pip, use any Python 3.10–3.12.

The first run downloads the model (~2 GB) and asks you to accept the Coqui model license.

## Usage

```bash
python clone.py --ref my_voice.wav --text "Hello there." --out hello.wav
python clone.py --ref my_voice.wav --text-file script.txt --out narration.wav --lang en
```

Or use the web UI (upload/record a clip, type text, click Generate):

```bash
pip install -r requirements.txt   # picks up gradio
python app.py
```

CLI options:

- `--ref`: 6–30 seconds of clean, single-speaker speech (wav/mp3/flac). Several files can be passed for a better match.
- `--lang`: en, es, fr, de, it, pt, pl, tr, ru, nl, cs, ar, zh-cn, ja, hu, ko, hi.
- `--device`: auto-detects cuda / mps / cpu; override if needed. CPU works but is slow.

- `--soften`: optional post-filter for a softer, clean sound. Darkens the tone (1.5 kHz and up) and limits the peak to −1 dBFS. `--soften-strength` (default 2.0) sets how dark; add `--breath` for a faint breath-like noise floor in the gaps. The web UI has a matching checkbox.
- `--speed` (default 1.0; lower values such as 0.85 sound slower but add distortion) and `--temperature` (default 0.4, steadier than XTTS's 0.65).

- `--reverb 0.25`: optional room reverb (0-1 wet mix; `--reverb-decay` sets the tail length in seconds). The web UI has a slider.

Tips: no background noise or music in the reference, steady volume, natural pace.
