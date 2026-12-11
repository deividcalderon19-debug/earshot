"""Compone por síntesis una música ambiental original que sigue las escenas del reel.

Pad modal en re dórico, bordón grave, percusión suave de membrana, notas largas de un viento soplado
y reverberación. Sin melodías pentatónicas ni efectos épicos: debe quedar por debajo de la voz.
Salida: build/music.wav (48 kHz, estéreo)
"""
import json, pathlib
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = pathlib.Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "src/data/timeline.json").read_text())
SR = 48000
T = TL["duration"] + 1.5
N = int(T * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(1995)
S = {s["id"]: s for s in TL["scenes"]}

def hz(note):
    names = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
    n, o = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names[n] + 12 * (o + 1) - 69) / 12)

def env_adsr(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = min(int(a * SR), n), min(int(r * SR), n)
    e[:na] = np.linspace(0, 1, na) ** 2
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e

# ---------- Pad por escenas ----------
CHORDS = {
    "s01": ["D2", "A2", "D3", "F3", "A3", "E4"],
    "s02": ["Bb1", "F2", "D3", "F3", "A3", "C4"],
    "s03": ["C2", "G2", "E3", "G3", "A3", "D4"],
    "s04": ["D2", "A2", "C3", "F3", "A3", "D4"],
    "s05": ["G1", "D2", "Bb2", "D3", "F3", "A3"],
    "s06": ["A1", "E2", "C3", "E3", "G3", "B3"],
    "s07": ["C2", "G2", "E3", "G3", "B3", "D4"],
    "s08": ["D2", "A2", "F3", "A3", "C4", "E4"],
    "s09": ["Bb1", "F2", "D3", "F3", "A3", "D4"],
    "s10": ["F1", "C2", "A2", "E3", "A3", "C4"],
    "outro": ["D2", "A2", "D3", "F3", "A3", "E4"],
}
pad = np.zeros((N, 2), np.float32)
for sid, notes in CHORDS.items():
    sc = S[sid]
    a0 = max(0.0, sc["start"] - 1.2); a1 = min(T, sc["end"] + (3.5 if sid == "outro" else 1.8))
    i0, i1 = int(a0 * SR), int(a1 * SR); n = i1 - i0; tt = np.arange(n) / SR
    e = env_adsr(n, 2.4, 2.6 if sid != "outro" else 4.0)
    bright = 1.9 if sid in ("s06", "s10") else (1.55 if sid == "s08" else 1.7)
    for k, note in enumerate(notes):
        f = hz(note); amp = 0.16 / (1 + 0.35 * k) * (0.7 if f < 80 else 1.0)
        for ch, det in ((0, -3.5), (1, 3.5)):
            ff = f * 2 ** (det / 1200); sig = np.zeros(n, np.float32)
            for h in range(1, 9):
                if ff * h > 6000: break
                sig += (1.0 / h ** bright) * np.sin(2 * np.pi * ff * h * tt + rng.random() * 6.28)
            lfo = 1 + 0.12 * np.sin(2 * np.pi * (0.05 + 0.02 * k) * tt + k)
            pad[i0:i1, ch] += amp * sig * e * lfo
pad = sosfilt(butter(2, 2600, "low", fs=SR, output="sos"), pad, axis=0)

# ---------- Bordón grave ----------
drone = (0.10 * np.sin(2 * np.pi * hz("D1") * t) + 0.05 * np.sin(2 * np.pi * hz("D2") * t + 1.0)).astype(np.float32)
drone *= env_adsr(N, 4.0, 5.0) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.03 * t))

# ---------- Percusión suave de membrana ----------
def drum(vel, dur=1.1, f0=105, f1=56):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt / 0.06)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.34)
    skin = sosfilt(butter(2, [250, 1400], "band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-tt / 0.025) * 0.22
    return (vel * (body + skin)).astype(np.float32)

perc = np.zeros(N, np.float32)
beat = 60 / 70
PATTERN = [(0, 1.0), (2.5, 0.45), (4, 0.8), (6.5, 0.4), (7.25, 0.25)]
def place(x, at, buf):
    i = int(at * SR); j = min(N, i + len(x))
    if 0 <= i < N: buf[i:j] += x[: j - i]
active = [("s02", "s05"), ("s07", "s09")]
for a, b in active:
    st, en = S[a]["start"] + 0.2, S[b]["end"] - 0.6
    bar = st
    while bar < en:
        for off, v in PATTERN:
            at = bar + off * beat
            if at < en:
                place(drum(0.42 * v * (0.85 + 0.3 * rng.random())), at, perc)
        bar += 8 * beat
place(drum(0.55, 2.0, 80, 44), S["s06"]["start"] + 0.35, perc)   # golpe grave: entrada a la tumba
place(drum(0.45, 2.2, 80, 44), S["outro"]["start"] + 0.1, perc)  # cierre

# sonaja muy discreta solo en Bonampak (los murales del Cuarto 1 muestran músicos)
shak = np.zeros(N, np.float32)
st, en = S["s08"]["start"] + 0.3, S["s08"]["end"] - 0.4
k = 0
while st + k * beat / 2 < en:
    at = st + k * beat / 2; n = int(0.09 * SR)
    burst = sosfilt(butter(2, [3500, 9000], "band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-np.arange(n) / SR / 0.025)
    place((0.05 if k % 2 else 0.032) * burst.astype(np.float32), at, shak); k += 1

# ---------- Viento soplado: notas largas, pocas ----------
def blown(note, dur, vel=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(note)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 4.8 * tt) * np.clip((tt - 0.5) / 0.6, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.09 * np.sin(3 * ph) + 0.03 * np.sin(4 * ph)
    breath = sosfilt(butter(2, [f * 0.8, f * 3.2], "band", fs=SR, output="sos"), rng.standard_normal(n)) * 0.55
    e = env_adsr(n, 0.45, 0.9) * (1 - 0.15 * tt / dur)
    return (vel * 0.07 * (tone + breath) * e).astype(np.float32)

wind = np.zeros(N, np.float32)
PHRASES = {  # (inicio relativo a la escena, nota, duración)
    "s01": [(5.5, "A3", 3.4)],
    "s03": [(1.2, "D4", 2.6), (4.2, "E4", 3.2)],
    "s04": [(2.0, "C4", 3.0), (5.6, "A3", 3.0)],
    "s06": [(3.0, "E4", 3.6), (7.0, "D4", 3.0)],
    "s07": [(1.5, "G3", 2.8), (5.0, "A3", 3.5)],
    "s09": [(1.0, "F4", 2.6), (4.0, "E4", 3.4)],
    "s10": [(1.4, "D4", 3.2), (5.0, "A3", 4.4)],
}
for sid, ph in PHRASES.items():
    for off, note, dur in ph:
        place(blown(note, dur), S[sid]["start"] + off, wind)

# ---------- Reverberación ----------
def ir(rt60=3.0, seed=0):
    r = np.random.default_rng(seed); n = int(rt60 * SR)
    tt = np.arange(n) / SR; decay = np.exp(-6.9 * tt / rt60)
    x = r.standard_normal(n) * decay
    x = sosfilt(butter(1, 3200, "low", fs=SR, output="sos"), x)
    x[: int(0.018 * SR)] = 0
    return (x / np.sqrt((x ** 2).sum())).astype(np.float32)
irL, irR = ir(3.2, 1), ir(3.2, 2)
def verb(mono, wet):
    return np.stack([fftconvolve(mono, irL)[:N], fftconvolve(mono, irR)[:N]], 1) * wet

dry_mono = perc + wind + shak
mix = pad * 0.9 + drone[:, None] * np.array([1, 1])
mix += np.stack([perc * 0.9, perc * 0.8], 1) + np.stack([wind * 0.7, wind * 0.9], 1) + np.stack([shak * 0.6, shak * 1.0], 1)
mix += verb(dry_mono, 0.55) + verb(pad.mean(1), 0.25)
mix = sosfilt(butter(2, 32, "high", fs=SR, output="sos"), mix, axis=0)
fade = np.ones(N, np.float32); fo = int(2.5 * SR); fade[-fo:] = np.linspace(1, 0, fo) ** 2
mix *= fade[:, None]
mix = np.tanh(mix * 1.2) / 1.2
mix /= np.abs(mix).max() / 0.7
(ROOT / "build").mkdir(exist_ok=True)
sf.write(ROOT / "build/music.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("música:", round(T, 2), "s")
