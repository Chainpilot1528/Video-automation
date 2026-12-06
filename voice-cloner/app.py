#!/usr/bin/env python3
"""Web UI for the voice cloner. Run: python app.py  (opens on http://127.0.0.1:7860)"""
from __future__ import annotations

import tempfile
from pathlib import Path

import gradio as gr

from clone import load_model, synthesize_to_file
from postprocess import add_reverb, soften

LANGS = ["en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko", "hi"]
_tts = None


def synthesize(ref_audio: str | None, text: str, lang: str, soft: bool, reverb: float):
    global _tts
    if not ref_audio:
        raise gr.Error("Upload or record a reference clip first.")
    if not text.strip():
        raise gr.Error("Enter some text to speak.")
    if _tts is None:
        _tts = load_model()
    out = Path(tempfile.mkdtemp()) / "output.wav"
    synthesize_to_file(_tts, text.strip(), [ref_audio], lang, str(out), temperature=0.4, speed=1.0)
    if soft:
        soften(str(out), str(out), ref_path=ref_audio, strength=2.0)
    if reverb > 0:
        add_reverb(str(out), str(out), wet=reverb)
    return str(out)


with gr.Blocks(title="Voice Cloner") as demo:
    gr.Markdown("# Voice Cloner\nOnly clone voices you own or have permission to use.")
    ref = gr.Audio(sources=["upload", "microphone"], type="filepath", label="Reference voice (6-30 s, clean speech)")
    text = gr.Textbox(lines=6, label="Text to speak")
    lang = gr.Dropdown(LANGS, value="en", label="Language")
    soft = gr.Checkbox(label="Soften (darker tone, breath noise floor, no clipping)", value=False)
    reverb = gr.Slider(0, 0.6, value=0, step=0.05, label="Reverb (0 = off)")
    btn = gr.Button("Generate", variant="primary")
    out = gr.Audio(label="Result", type="filepath")
    btn.click(synthesize, [ref, text, lang, soft, reverb], out)

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1")
