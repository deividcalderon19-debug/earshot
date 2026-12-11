"""Transcribe a IPA los nombres propios de la narración para revisar su pronunciación.

Usa wav2vec2-lv-60-espeak-cv-ft (ONNX) y los tiempos de palabra de Edge TTS.
Uso: python3 tools/check_pronunciation.py MODELO.onnx VOCAB.json
"""
import json, pathlib, subprocess, sys
import numpy as np
import onnxruntime as ort

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = {"Mesoamérica", "Teotihuacán", "Tetitla", "Tepantitla", "Atetelco", "Cacaxtla", "zapotecos", "Monte", "Albán",
         "Tajín", "Bonampak", "Tulum", "mesoamericanas", "mesoamericanos", "cosmovisión", "glifos"}

model, vocab = sys.argv[1], json.load(open(sys.argv[2]))
inv = {v: k for k, v in vocab.items()}
sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])

def load(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)

def phones(x):
    x = (x - x.mean()) / (x.std() + 1e-7)
    logits = sess.run(None, {sess.get_inputs()[0].name: x[None, :].astype(np.float32)})[0][0]
    ids = logits.argmax(-1)
    out, prev = [], -1
    for i in ids:
        if i != prev and i > 3:
            out.append(inv[int(i)])
        prev = i
    return " ".join(out)

for words_file in sorted((ROOT / "build/tts").glob("*.words.json")):
    sid = words_file.name.split(".")[0]
    audio = load(ROOT / f"build/tts/{sid}.mp3")
    for w in json.load(open(words_file)):
        name = w.get("display", w["text"])
        if name in NAMES:
            a, b = int(max(0, w["start"] - 0.06) * 16000), int((w["end"] + 0.06) * 16000)
            print(f"{sid} {name:16s} -> {phones(audio[a:b])}")
