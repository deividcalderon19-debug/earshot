"""Mezcla narración, música y efectos según la línea de tiempo, con la música atenuada bajo la voz.

Salida: public/audio/mezcla.wav (la usa Remotion) y build/mezcla_pre.wav. Normaliza a -14 LUFS / -1.5 dBTP.
"""
import json, pathlib, subprocess
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = pathlib.Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "src/data/timeline.json").read_text())
SR = 48000
N = int(TL["duration"] * SR)
S = {s["id"]: s for s in TL["scenes"]}

def load(p):
    x, sr = sf.read(p, dtype="float32", always_2d=True)
    assert sr == SR, (p, sr)
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)

def db(x): return 10 ** (x / 20)

voice = load(ROOT / "public/audio/narracion.wav")[:N]
voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))
music = load(ROOT / "build/music.wav")[:N]
music = np.pad(music, ((0, N - len(music)), (0, 0)))

# Ducking: envolvente de la voz (ataque 40 ms, relajación 450 ms) -> hasta -7 dB en la música
v = np.abs(voice.mean(1))
win = int(0.05 * SR); rms = np.sqrt(np.convolve(v ** 2, np.ones(win) / win, "same"))
envl = np.zeros_like(rms); a, r = np.exp(-1 / (0.04 * SR)), np.exp(-1 / (0.45 * SR)); prev = 0.0
for i in range(0, N, 32):  # resolución de 32 muestras basta para una envolvente
    x = rms[i]; c = a if x > prev else r; prev = c * prev + (1 - c) * x; envl[i:i + 32] = prev
norm = np.clip(envl / (np.percentile(envl[envl > 1e-4], 90) + 1e-9), 0, 1)
duck = db(-7.0 * norm)[:, None]
music_bus = music * db(-17.0) * duck

sfx = np.zeros((N, 2), np.float32)
def put(name, at, gain_db=0.0, length=None, fade=0.6):
    x = load(ROOT / f"public/audio/sfx/{name}.wav") * db(gain_db)
    if length is not None:
        n = int(length * SR)
        x = np.resize(x, (n, 2)) if n > len(x) else x[:n].copy()
        f = int(fade * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(at * SR); j = min(N, i + len(x))
    if i < N: sfx[i:j] += x[: j - i]

# Ambientes (muy bajos)
put("amb_wind", 0.0, -2, S["s02"]["start"] + 1.0, fade=1.5)
put("amb_wind", S["s06"]["start"], -6, S["s06"]["end"] - S["s06"]["start"] + 0.8, fade=1.0)
put("amb_forest", S["s08"]["start"] - 0.3, -4, S["s08"]["end"] - S["s08"]["start"] + 0.6, fade=1.2)
put("amb_waves", S["s09"]["start"] - 0.3, -1, S["s09"]["end"] - S["s09"]["start"] + 0.8, fade=1.2)
put("amb_wind", S["outro"]["start"] - 0.5, -4, S["outro"]["end"] - S["outro"]["start"] + 0.5, fade=1.0)
# Transiciones de pigmento: soplo + roce seco, centrados en el corte
for k, sc in enumerate(TL["scenes"][1:], 1):
    cut = sc["start"]
    put("whoosh_airy", cut - 1.35, -6)
    put("brush_dry", cut - 1.2, -12 if k % 2 else -14)
put("swell_air", 3.2, -8)                          # aparece el color en la escena 1
put("whoosh_low", S["s06"]["start"] + 0.1, -5)    # entrada a la cámara funeraria
put("page", S["s02"]["start"] + 1.4, -8)          # collage de murales

mix = voice * db(0.0) + music_bus + sfx * db(-3.0)
mix = sosfilt(butter(2, 28, "high", fs=SR, output="sos"), mix, axis=0)
pre = ROOT / "build/mezcla_pre.wav"
sf.write(pre, mix.astype(np.float32), SR, subtype="FLOAT")

# Normalización EBU R128 en dos pasadas: -14 LUFS integrados, -1.5 dBTP
first = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
js = json.loads(first[first.rindex("{"): first.rindex("}") + 1])
flt = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
       f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af", flt, "-ar", str(SR), "-c:a", "pcm_s16le",
                str(ROOT / "public/audio/mezcla.wav")], check=True)
check = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ROOT / "public/audio/mezcla.wav"), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
cj = json.loads(check[check.rindex("{"): check.rindex("}") + 1])
print(f"mezcla: {cj['input_i']} LUFS, pico {cj['input_tp']} dBTP, LRA {cj['input_lra']}")
