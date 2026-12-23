"""Partitura original, efectos y mezcla del reel, sincronizados con src/data/timeline.json.

Lee la narración (audio-src/narracion.wav) y la biblioteca de audio-src/lib (tools/sonidos.py). Escribe
  public/audio/mezcla.flac                             mezcla final: -14 LUFS, pico real por debajo de -1 dBTP
  audio-src/stems/{narracion,musica,efectos}.flac     pistas separadas, con la misma ganancia que en la mezcla
Uso: python tools/mezcla.py
"""
import json
import pathlib
import re
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

R = pathlib.Path(__file__).resolve().parent.parent
LIB, SR = R / "audio-src/lib", 48000
TL = json.loads((R / "src/data/timeline.json").read_text())
ESC = {e["id"]: e for e in TL["escenas"]}
N = int(TL["duracion"] * SR)
db = lambda x: 10 ** (x / 20)
HZ = {f"{n}{o}": 440 * 2 ** ((i - 9) / 12 + (o - 4)) for i, n in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]) for o in range(7)}


def dice(e, p, n=1):
    f = lambda s: re.sub(r"[^\w-]", "", s.lower())
    return [w["s"] for w in ESC[e]["palabras"] if f(w["w"]) == f(p)][n - 1]


_c = {}


def lee(k):
    if k not in _c:
        x, sr = sf.read(LIB / f"{k}.wav", dtype="float32")
        assert sr == SR, k
        _c[k] = x if x.ndim == 1 else x.mean(axis=1)
    return _c[k]


def ritmo(x, k):
    """Cambia velocidad y altura a la vez (interpolación lineal)."""
    return np.interp(np.arange(int(len(x) / k)) * k, np.arange(len(x)), x).astype(np.float32)


def filtra(x, f, tipo="low", o=2):
    return signal.lfilter(*signal.butter(o, f, btype=tipo, fs=SR), x, axis=0).astype(np.float32)


class Pista:
    def __init__(self):
        self.x = np.zeros((N, 2), np.float32)

    def pon(self, s, t, g=0.0, pan=0.0, entra=0.0, sale=0.0, dur=None):
        s = np.asarray(s, np.float32)
        s = s[: int(dur * SR)] if dur else s
        if s.ndim == 1:
            a = (pan + 1) * np.pi / 4
            s = np.stack([s * np.cos(a), s * np.sin(a)], 1) * np.sqrt(2)
        s = s * db(g)
        if entra:
            k = min(len(s), int(entra * SR)); s[:k] *= np.linspace(0, 1, k)[:, None] ** 2
        if sale:
            k = min(len(s), int(sale * SR)); s[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
        i = int(round(t * SR))
        if i < 0:
            s, i = s[-i:], 0
        j = min(N, i + len(s))
        if j > i:
            self.x[i:j] += s[: j - i]


def bucle(k, d):
    x = lee(k); f = int(0.6 * SR); y = x[:-f].copy(); y[:f] = x[:f] * np.linspace(0, 1, f) + x[-f:] * np.linspace(1, 0, f)   # unión sin corte
    return np.tile(y, int(np.ceil(d * SR / len(y))) + 1)[: int(d * SR)]


def colchon(notas, d, ataque=1.2, cae=1.6, brillo=0.4, sem=0):
    """Cuerdas suaves: parciales con desafinación lenta, en estéreo."""
    r, t = np.random.default_rng(sem), np.arange(int(d * SR)) / SR; y = np.zeros((len(t), 2))
    for f in (HZ[n] for n in notas):
        for c, des in ((0, -0.0024), (1, 0.0024)):
            for v in (-1, 0, 1):
                ff = f * (1 + des * v + 0.0007 * r.standard_normal()); fase = 2 * np.pi * ff * t + 0.9 * np.sin(2 * np.pi * (0.12 + 0.06 * r.random()) * t + r.random() * 6)
                for h in range(1, 7):
                    y[:, c] += np.sin(h * fase + r.random() * 6.28) / h * np.exp(-(h - 1) * (1.25 - brillo))
    env = (np.minimum(1, t / ataque) * np.clip((d - t) / cae, 0, 1)) ** 1.4 * (1 + 0.06 * np.sin(2 * np.pi * 0.19 * t))
    return filtra(y * env[:, None], 1500 + brillo * 2400) / (len(notas) * 9)


def ocarina(f, d, sem=0):
    """Aerófono de barro sintetizado: fundamental, vibrato tardío y soplo."""
    r, t = np.random.default_rng(sem), np.arange(int(d * SR)) / SR; vib = 1 + 0.0055 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - 0.3) / 0.5, 0, 1) - 0.018 * np.exp(-t / 0.045)
    fase = 2 * np.pi * f * np.cumsum(vib) / SR; tono = np.sin(fase) + 0.10 * np.sin(2 * fase + 0.4) + 0.05 * np.sin(3 * fase + 1.1); soplo = filtra(r.standard_normal(len(t)), [f * 0.8, f * 3], "band") * 0.3
    return ((tono * 0.55 + soplo) * np.clip(t / 0.1, 0, 1) * np.clip((d - t) / 0.4, 0, 1)).astype(np.float32) * 0.5


AC = {  # colchón, bajo, notas de la percusión de láminas, notas del arpa
    "Dm": (["D3", "A3", "F3"], "D2", ["D3", "A3", "D4", "F4"], ["D4", "F4", "A4", "D5"]), "Bb": (["Bb2", "F3", "D3"], "Bb1", ["D3", "F3", "D4", "F4"], ["Bb4", "D5", "F5", "D5"]),
    "F": (["F3", "C4", "A3"], "F2", ["F3", "C4", "F4", "A4"], ["F4", "A4", "C5", "F5"]), "C": (["C3", "G3", "E3"], "C2", ["G3", "C4", "G4", "C5"], ["E4", "G4", "C5", "E5"]),
    "Gm": (["G2", "D3", "Bb3"], "G2", ["G3", "D4", "G4", "D4"], ["G4", "Bb4", "D5", "Bb4"]), "A": (["A2", "E3", "D3"], "A2", ["A3", "D4", "A4", "D4"], ["A4", "D5", "E5", "D5"]),
}


def compone(m, e):
    lam = lambda n: filtra(lee(f"marimba_{n}"), 1500)                              # láminas de madera, oscurecidas a la manera de un teponaztli
    def tramo(a, b, acordes, nivel, brillo=0.35, arpa=False, sem=0):
        L = (b - a) / len(acordes); p = L / 4
        for i, ac in enumerate(acordes):
            t, (col, bajo, ls, ar) = a + i * L, AC[ac]; m.pon(colchon(col, L + 1.6, 1.0, 1.5, brillo, sem + i), t - 0.35, -1.5); m.pon(lee(f"bajo_{bajo}"), t, -9)
            if nivel >= 1:
                for k, q in enumerate([0, 1.5, 2, 3] if nivel == 1 else [0, 0.75, 1.5, 2, 2.75, 3.5]):
                    m.pon(lam(ls[k % 4]), t + q * p, -13 + (2 if q == 0 else 0), 0.3 * np.sin(k * 1.9))
            if nivel >= 2:
                for q, g in ((0, -14), (2, -19), (3.5, -21)): m.pon(lee("tom"), t + q * p, g)
                for k in range(8): m.pon(lee("sonaja"), t + k * p / 2, -27 + (3 if k % 2 else 0), 0.45)
            if nivel >= 3: m.pon(lee("bombo"), t, -17, dur=2.2, sale=1.0)
            if arpa:
                for k in range(8): m.pon(lee(f"arpa_{ar[k % 4]}"), t + k * p / 2, -20 + (2 if k == 0 else 0), -0.4 + 0.1 * k)
    def melodia(t, ns, g=-15, pan=0.1, sem=0):
        for k, (n, d) in enumerate(ns): m.pon(ocarina(HZ[n], d + 0.28, sem + k), t, g, pan); t += d
    ini = {k: v["ini"] for k, v in ESC.items()}; fin = {k: v["fin"] for k, v in ESC.items()}

    # 1 · obertura: bordón, cuenco y viento; la percusión espera
    a, b = ini["s1"], fin["s1"]
    m.pon(colchon(["D2", "A2"], b + 1.5, 1.2, 2.2, 0.12, 1), -0.2, 1); m.pon(colchon(["D3", "F3", "A3"], 8.6, 2.5, 2.0, 0.25, 2), 4.6, -4)
    m.pon(lee("bombo"), 0.12, -8, dur=3.0, sale=1.5); m.pon(lee("cuenco_D3"), 0.15, -11); e.pon(bucle("viento", b + 1), 0, -21, entra=0.8, sale=1.5); e.pon(lee("aire_grave"), 0.0, -18)
    melodia(4.55, [("A4", 0.55), ("D5", 1.5)], -16, 0.2, 1); melodia(12.0, [("F4", 0.45), ("A4", 1.2)], -18, -0.2, 5)
    for t, p in ((dice("s1", "historiadora") - 0.5, -0.4), (dice("s1", "imágenes") - 0.4, 0.4), (dice("s1", "valores") - 0.5, 0.2)): e.pon(lee("aire_suave"), t, -21, p)
    for t in (5.7, 7.9, 10.3): m.pon(lee("tom"), t, -20)

    # 2 · orígenes
    a, b = ini["s2"], fin["s2"]; m.pon(lee("cuenco_A3"), a, -15); tramo(a, b, ["Dm", "Bb", "Gm", "Dm"], 1, 0.3, sem=20)
    e.pon(lee("aire_largo"), a - 0.7, -20); post = dice("s2", "Posteriormente"); e.pon(lee("barrido"), post - 0.7, -19)
    for k in range(3): e.pon(lee(f"crotal_{['D6', 'F6', 'A6'][k]}"), post + 0.3 + k * 0.35, -27, -0.4 + 0.4 * k)
    c = dice("s2", "esculturas"); e.pon(lee("aliento"), c - 1.5, -21); e.pon(lee("golpe_piedra"), c + 0.25, -17, dur=2.5, sale=1.2); e.pon(lee("bombo"), c + 0.25, -12, dur=3.0, sale=1.5); melodia(25.85, [("A4", 0.4), ("C5", 0.4), ("D5", 1.1)], -17, 0.2, 9)

    # 3 · Clásico: entra el pulso
    a, b = ini["s3"], fin["s3"]; tramo(a, b, ["F", "C", "Gm", "Dm", "Bb"], 2, 0.42, sem=30); e.pon(lee("aire_largo"), a - 0.7, -20)
    for k in range(5): e.pon(lee(f"crotal_{['D6', 'F6', 'A6', 'F6', 'A6'][k]}"), a + [0.35, 0.75, 1.15, 1.6, 2.0][k], -28, -0.5 + 0.25 * k)
    d = dice("s3", "desarrollaron"); e.pon(lee("barrido"), d - 0.7, -19); e.pon(lee("aire_largo"), d + 0.7, -22)
    for w, n in (("Sus", 1), ("la", 2), ("arquitectura", 1)): e.pon(lee("barrido"), dice("s3", w, n) - 0.55, -21, 0.3 if n == 2 else -0.3)
    q = dice("s3", "arquitectura")
    for k in range(3): e.pon(lee("posar"), q + 0.15 + k * 0.32, -13, -0.3 + 0.3 * k); e.pon(lee("madera"), q + 0.15 + k * 0.32, -24)
    e.pon(lee("aire_suave"), dice("s3", "aunque") - 0.4, -20); melodia(40.75, [("D5", 0.5), ("C5", 0.4), ("A4", 1.0)], -18, -0.2, 12)

    # 4 · dos espacios: láminas para el área maya; bordón, viento y tambor para Teotihuacán
    a, b = ini["s4"], fin["s4"]; t2, p = dice("s4", "arte", 2) - 0.2, dice("s4", "Pasztory"); e.pon(lee("aire_grave"), a - 0.4, -17)
    tramo(a, t2, ["Bb", "C"], 1, 0.4, arpa=True, sem=40); tramo(t2, p, ["Dm", "Gm"], 0, 0.25, sem=44); tramo(p, b, ["Bb", "A"], 1, 0.35, sem=47)
    e.pon(bucle("viento_alto", p - t2 + 2), t2 - 0.6, -21, entra=1.0, sale=1.5); e.pon(lee("aire_largo"), t2 - 0.8, -20)
    for k in range(6): m.pon(lee("tom"), t2 + 0.2 + k * (p - t2) / 6, -13 if k % 2 == 0 else -18)
    for w in ("gobernantes", "acontecimientos", "dinastías", "deidades", "figuras"): e.pon(lee("barrido"), dice("s4", w) - 0.6, -24, 0.3)
    m.pon(lee("cuenco_D4"), p - 0.2, -17); melodia(57.65, [("A4", 0.5), ("G4", 1.2)], -18, 0.1, 15)

    # 5 · contacto y transformación
    a, b = ini["s5"], fin["s5"]; tramo(a, b, ["Gm", "Dm", "Bb", "C"], 2, 0.42, sem=50); e.pon(lee("aire_largo"), a - 0.7, -20)
    for k in range(4): e.pon(lee(f"crotal_{['D6', 'A6', 'F6', 'A6'][k]}"), a + [1.0, 1.2, 1.4, 1.65][k], -28, -0.4 + 0.3 * k)
    for w in ("Cacaxtla", "Xochicalco"): e.pon(lee("barrido"), dice("s5", w) - 0.6, -20)
    for w, g in (("combinaron", -13), ("reflejando", -12)): t = dice("s5", w); e.pon(lee("aire_grave"), t - 0.4, -19); e.pon(lee("bombo"), t + 0.2, g, dur=2.6, sale=1.2)
    e.pon(bucle("viento", 4.4), dice("s5", "reflejando") - 0.3, -22, entra=0.8, sale=1.2)

    # 6 · Posclásico: arpa y papel
    a, b = ini["s6"], fin["s6"]; tramo(a, b, ["F", "C", "Dm", "Bb"], 1, 0.5, arpa=True, sem=60); e.pon(lee("aire_suave"), a - 0.4, -18)
    for k in range(3): e.pon(lee("pagina"), a + 0.25 + k * 0.62, -16 - k, -0.4 + 0.4 * k)
    e.pon(lee("papel"), a + 0.1, -18)
    for w in ("cerámica", "objetos", "difusión"): t = dice("s6", w); e.pon(lee("barrido"), t - 0.6, -22); e.pon(lee("posar"), t + 0.1, -18)
    m.pon(lee("crotal_A6"), dice("s6", "objetos") + 0.5, -22, 0.3); e.pon(lee("aire_largo"), dice("s6", "cuyos") - 0.8, -20)
    for k in range(5): e.pon(lee(f"crotal_{['D6', 'F6', 'A6', 'F6', 'D6'][k]}"), dice("s6", "cuyos") + 0.2 + k * 0.55, -29, -0.5 + 0.25 * k)
    melodia(81.55, [("D5", 0.45), ("E5", 0.4), ("F5", 1.1)], -18, -0.1, 21)

    # 7 · Tenochtitlan: el tambor grave
    a, b = ini["s7"], fin["s7"]; tramo(a, b, ["Dm", "C", "Bb", "A"], 3, 0.5, sem=70); e.pon(lee("aire_grave"), a - 0.5, -16); e.pon(bucle("agua", 3.6), a - 0.2, -34, entra=0.8, sale=1.2); e.pon(bucle("viento", 4.0), a - 0.3, -24, entra=0.8, sale=1.0)
    for t in (dice("s7", "un"), dice("s7", "en") + 0.2, dice("s7", "y", 2)): e.pon(lee("aire_suave"), t - 0.5, -19); e.pon(lee("golpe_piedra"), t + 0.05, -21, dur=2.0, sale=1.0)

    # 8 · galería y cierre: resolución en re mayor
    a, b, z = ini["s8"], fin["s8"], ini["cierre"]; tramo(a, z, ["Bb", "F", "C"], 1, 0.5, arpa=True, sem=80); m.pon(lee("cuenco_D4"), a, -14); e.pon(lee("aire_largo"), a - 0.7, -19); e.pon(lee("aliento"), z - 1.6, -17)
    m.pon(colchon(["D3", "A3", "F#3", "D4"], TL["duracion"] - z + 1.0, 0.8, 2.4, 0.45, 90), z - 0.25, 0.5); m.pon(lee("bajo_D2"), z + 0.05, -6); m.pon(lee("bombo"), z + 0.05, -9, dur=3.6, sale=2); m.pon(lee("cuenco_D3"), z + 0.05, -10)
    for k, n in enumerate(["D4", "A4", "D5", "F#5", "A5"]): m.pon(lee(f"arpa_{n.replace('#', 's')}"), z + 0.25 + k * 0.15, -13 - k * 0.7, -0.4 + 0.2 * k)
    melodia(z + 1.15, [("A4", 0.55), ("D5", 1.9)], -15, 0.0, 33)


def envolvente(x, sube=0.04, baja=0.5):
    h = 480; f = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), h)) / h); y = np.zeros_like(f); a, b, s = np.exp(-h / (sube * SR)), np.exp(-h / (baja * SR)), 0.0
    for i, v in enumerate(f):
        k = a if v > s else b; s = k * s + (1 - k) * v; y[i] = s
    return np.interp(np.arange(len(x)), np.arange(len(y)) * h, y).astype(np.float32)


def mide(ruta):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(ruta), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; r = r[r.rfind("Summary:"):]
    return float(r.split("I:")[1].split("LUFS")[0]), float(r.split("Peak:")[1].split("dBFS")[0])


def main():
    v, _ = sf.read(R / "audio-src/narracion.wav", dtype="float32"); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = filtra(v, 75, "high"); v = v + 0.10 * filtra(v, [2400, 5200], "band", 1)
    env = envolvente(v, 0.008, 0.12); um = 0.10; v *= np.where(env > um, (np.maximum(env, 1e-6) / um) ** (1 / 2.2 - 1), 1).astype(np.float32); v *= 0.5 / np.abs(v).max()      # compresión 2.2:1
    s = signal.sosfiltfilt(signal.butter(2, [4800, 10500], "band", fs=SR, output="sos"), v).astype(np.float32); es = envolvente(s, 0.002, 0.045); us = 0.026; v = v - s * (1 - np.where(es > us, (np.maximum(es, 1e-6) / us) ** -0.62, 1).astype(np.float32))      # atenuación de eses
    m, e = Pista(), Pista(); compone(m, e)
    r = np.random.default_rng(1); t = np.arange(int(2.8 * SR)) / SR; ir = filtra(r.standard_normal((len(t), 2)) * np.exp(-t / 0.42)[:, None], 4800, o=1); ir[: int(0.014 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
    hum = np.stack([signal.fftconvolve(0.9 * m.x[:, c] + 0.4 * e.x[:, c] + 0.05 * v, ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32); m.x = m.x * 0.8 + hum * 0.42
    act = np.clip(envolvente(v) / 0.05, 0, 1)[:, None]; m.x *= 1 - act * (1 - db(-7.5)); e.x *= 1 - act * (1 - db(-4))
    st = {"narracion": np.stack([v, v], 1), "musica": m.x * db(-7), "efectos": e.x * db(1)}; fin = np.ones(N, np.float32); k = int(0.7 * SR); fin[-k:] = np.linspace(1, 0, k) ** 1.5
    mez = sum(st.values()) * fin[:, None]; sal, tmp, g = R / "public/audio/mezcla.flac", R / "audio-src/tmp.wav", 0.0
    for _ in range(4):
        sf.write(tmp, mez * db(g), SR, subtype="FLOAT"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", "aresample=192000,alimiter=limit=0.85:attack=3:release=70:level=false,aresample=48000", "-c:a", "flac", "-sample_fmt", "s16", str(sal)], check=True)
        I, tp = mide(sal)
        if abs(I + 14) < 0.15: break
        g += -14 - I
    tmp.unlink(); (R / "audio-src/stems").mkdir(exist_ok=True)
    for k2, x in st.items(): sf.write(R / f"audio-src/stems/{k2}.flac", np.clip(x * fin[:, None] * db(g), -1, 1), SR)
    habla = act[:, 0] > 0.6; rms = lambda x: 20 * np.log10(np.sqrt((x[habla] ** 2).mean()) + 1e-9)
    print(f"mezcla: {I:.1f} LUFS, pico {tp:.1f} dBTP, ganancia {g:.1f} dB · mientras hay voz: voz {rms(st['narracion']):.1f}, música {rms(st['musica']):.1f}, efectos {rms(st['efectos']):.1f} dB RMS (antes de ganancia)")


if __name__ == "__main__":
    main()
