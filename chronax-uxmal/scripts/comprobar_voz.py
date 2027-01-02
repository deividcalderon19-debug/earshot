"""Transcribe la narración (palabras y fonemas) para revisar la pronunciación."""
import json, sys, subprocess
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parent.parent
def audio(p):
    b = subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).copy()
arch = [Path(a) for a in sys.argv[1:]] or sorted((RAIZ/"audio"/"narracion").glob("s*.mp3"))
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
for a in arch:
    seg,_ = m.transcribe(audio(a), language="es", beam_size=3)
    print(a.stem, "|", " ".join(s.text.strip() for s in seg), flush=True)
