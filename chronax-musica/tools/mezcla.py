"""Efectos y mezcla del reel, sincronizados con src/data/timeline.json.

Lee la narración (audio-src/narracion.wav), la partitura (tools/musica.py) y los efectos (tools/sonidos.py). Escribe
  public/audio/mezcla.flac                             mezcla final: -14 LUFS, pico real por debajo de -1 dBTP
  audio-src/stems/{narracion,musica,efectos}.flac     pistas separadas, con la misma ganancia que en la mezcla
Uso: python tools/mezcla.py
"""
import json
import pathlib
import re
import subprocess

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import signal

R = pathlib.Path(__file__).resolve().parent.parent
LIB, SR = R / "audio-src/lib", 48000
TL = json.loads((R / "src/data/timeline.json").read_text())
ESC = {e["id"]: e for e in TL["escenas"]}
N = int(TL["duracion"] * SR)
db = lambda x: 10 ** (x / 20)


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


def envolvente(x, sube=0.04, baja=0.5):
    h = 480; f = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), h)) / h); y = np.zeros_like(f); a, b, s = np.exp(-h / (sube * SR)), np.exp(-h / (baja * SR)), 0.0
    for i, v in enumerate(f):
        k = a if v > s else b; s = k * s + (1 - k) * v; y[i] = s
    return np.interp(np.arange(len(x)), np.arange(len(y)) * h, y).astype(np.float32)


def mide(ruta):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(ruta), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; r = r[r.rfind("Summary:"):]
    return float(r.split("I:")[1].split("LUFS")[0]), float(r.split("Peak:")[1].split("dBFS")[0])


def pasada(x0, d, f0=300, f1=5200, sem=0):
    """Roce de brocha: ruido filtrado con la presión del trazo."""
    r = np.random.default_rng(sem); t = np.arange(int(d * SR)) / SR; y = filtra(r.standard_normal(len(t)), [f0, f1], "band") * np.sin(np.pi * t / d) ** 1.6 * (1 + 0.5 * filtra(r.standard_normal(len(t)), 28)); return (y * x0).astype(np.float32)


def rebote(retardo=0.06, n=22, chirrido=False, sem=0):
    """Palmada y su regreso. Con `chirrido`, cada peldaño devuelve el golpe un poco más tarde y el eco baja de tono."""
    p = lee("palmada"); L = int(1.6 * SR); y = np.zeros(L, np.float32); y[: len(p)] += p; q = filtra(p, 5200)
    if chirrido:
        base, h = 0.17, 0.0
        for k in range(46):
            d = 2 * np.hypot(12 + 0.262 * k, 0.262 * k) / 343 + base - 0.07; i = int(d * SR); g = q[: int(0.006 * SR)] * np.linspace(1, 0, int(0.006 * SR)); y[i:i + len(g)] += g * 0.42 * np.exp(-k / 40)
    else:
        r = np.random.default_rng(sem)
        for k in range(n): i = int((retardo * (k + 1) * r.uniform(0.85, 1.2)) * SR); e = min(L, i + len(q)); i < L and y.__setitem__(slice(i, e), y[i:e] + q[: e - i] * 0.36 * 0.8 ** k)
    return y


def zumbido(d):
    """Amplificador encendido: 60 Hz con armónicos y siseo."""
    t = np.arange(int(d * SR)) / SR; y = sum(a * np.sin(2 * np.pi * 60 * h * t + h) for h, a in ((1, .5), (2, 1), (3, .5), (4, .6), (6, .35), (8, .2), (10, .12))) * 0.12; return (y + np.random.default_rng(4).standard_normal(len(t)) * 0.02).astype(np.float32)


def proyector(d):
    t = np.arange(int(d * SR)) / SR; y = np.zeros(len(t)); r = np.random.default_rng(6)
    for q in np.arange(0, d - 0.03, 1 / 18): i = int(q * SR); k = int(0.022 * SR); y[i:i + k] += r.standard_normal(k) * np.exp(-np.arange(k) / SR / 0.005) * r.uniform(0.7, 1)
    return filtra(y, [700, 4200], "band") * 0.5


def efectos(e):
    ini = {k: v["ini"] for k, v in ESC.items()}; fin = {k: v["fin"] for k, v in ESC.items()}; pon = e.pon
    def cambio(t, g=-19, grave=False, pan=0.0): pon(lee("aire_largo" if grave else "aire_grave"), t - (1.3 if grave else 0.4), g, pan)
    for k in ("s2", "s3", "s4", "s5", "s6", "s8", "s9"): cambio(ini[k], -15, True)
    # 1
    pon(bucle("viento", 5.2), 0, -20, entra=0.4, sale=1.4); pon(lee("bombo"), 0.0, -8); pon(lee("aire_grave"), 0.0, -14)
    pon(lee("aliento"), 2.0, -16); [pon(lee(f"crotal_{n}"), 2.5 + k * 0.17, -26, -0.5 + 0.2 * k) for k, n in enumerate(("D6", "A6", "F6", "A6", "D6", "F6"))]
    for w, n in (("sinfónica", 1), ("el", 1), ("la", 3), ("hasta", 1)): pon(lee("corte"), dice("s1", w, n) - 0.30, -13)
    # 2
    for t in (dice("s2", "instrumentos") - 0.1, dice("s2", "prácticas") - 0.7): cambio(t, -18)
    for k, w in enumerate(("Entre", "teponaztlis", "ocarinas", "flautas", "cascabeles", "trompetas")): pon(lee("barrido"), dice("s2", w) - 1.0, -20, 0.4 * (-1) ** k)
    # 3
    a = ini["s3"]; [pon(pasada(0.55, 0.46, sem=k), a + 0.25 + k * 0.52, -13, 0.35 * (-1) ** k) for k in range(5)]; p = dice("s3", "permiten"); pon(lee("enciende"), p - 0.2, -19)
    r = np.arange(int(2.6 * SR)) / SR; pon(np.sin(2 * np.pi * (520 * r + 90 * r ** 2)) * np.sin(np.pi * r / 2.6) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * r)) * 0.3, p + 0.1, -27)
    cambio(dice("s3", "posibles"), -18); pon(lee("bombo"), dice("s3", "desconocemos") + 0.1, -10); pon(lee("sub"), dice("s3", "desconocemos") + 0.1, -13)
    # 4
    for w in ("Carlos", "Silvestre"): pon(lee("papel"), dice("s4", w) - 0.12, -17); pon(lee("barrido"), dice("s4", w) - 1.1, -20)
    cambio(dice("s4", "representaciones"), -18); cambio(dice("s4", "Obras") - 0.2, -17); m = dice("s4", "México"); pon(lee("golpe"), m - 0.2, -15, dur=3, sale=1.5); pon(lee("platillo"), dice("s4", "una") - 4.6, -21)
    # 5
    u = dice("s5", "músico"); pon(lee("cuenco_A3"), u, -20); pon(lee("crotal_A6"), u, -23, -0.3); cambio(dice("s5", "Jorge"), -18); i = dice("s5", "instrumentos"); cambio(i, -18); pon(lee("tecla"), i + 0.5, -18, -0.3); pon(lee("enciende"), dice("s5", "sintetizadores") - 0.5, -19, 0.2); pon(lee("cinta"), dice("s5", "percusiones") - 0.2, -25, -0.3); pon(zumbido(3.0), dice("s5", "guitarras") - 0.3, -30, entra=0.2, sale=0.8)
    s = dice("s5", "Su"); pon(lee("golpe"), s - 0.1, -14, dur=3.4, sale=1.6); cambio(dice("s5", "crear"), -18)
    # 6: los volúmenes de barro se vuelven pieza; después se abren las vitrinas y se encienden las luces
    el, ob, nu = dice("s6", "elaborado"), dice("s6", "objetos"), dice("s6", "nuevas")
    for k in range(4): t = el - 0.1 + k * 0.62; pon(lee("aliento"), t - 0.9, -23, -0.4 + 0.27 * k); pon(lee("vidrio"), t + 0.8, -22, -0.4 + 0.27 * k)
    cambio(dice("s6", "integrándolos"), -18); [pon(lee("vidrio"), ob + 0.15 + k * 0.16, -17, -0.4 + 0.27 * k) for k in range(4)]; pon(lee("aliento"), ob - 0.9, -17); [pon(lee("luz"), ob + 0.7 + k * 0.42, -17, -0.5 + 0.33 * k, dur=1.2, sale=0.6) for k in range(4)]; pon(zumbido(4.6), ob + 0.7, -27, entra=0.6, sale=0.3); pon(lee("publico"), nu - 0.6, -27, entra=1.5, sale=2.5)
    # 7
    a = ini["s7"]; pon(lee("sube"), a - 2.15, -15); pon(lee("golpe"), a, -11, dur=3, sale=1.5); pon(lee("publico"), a - 0.4, -24, entra=0.6, sale=2.5); ag = dice("s7", "Agrupaciones")
    for w in ("Agrupaciones", "mitología", "iconografía", "instrumentación"): pon(lee("corte_grave"), dice("s7", w) - 0.35, -15)
    q = dice("s7", "Este"); cambio(q - 0.1, -16); pon(lee("pagina"), q + 0.1, -13); pon(lee("libro"), q + 1.5, -13); im = dice("s7", "imaginarios"); pon(lee("sube"), im - 2.18, -14); pon(lee("bombo"), im, -5); pon(lee("golpe"), im, -9, dur=3, sale=1.4)
    # 8: palmadas y ecos; son un esquema sonoro, no una medición
    a, z = ini["s8"], fin["s8"]; pon(lee("golpe"), a, -10, dur=4.5, sale=2.5); pon(bucle("viento", z - a + 1), a, -24, entra=1.5, sale=1.5); [pon(rebote(0.055, sem=k), a + t, -11, 0.15 * (-1) ** k) for k, t in enumerate((1.6, 2.9, 4.1))]; cambio(dice("s8", "Investigaciones"), -18)
    for w in ("Chichén", "Palenque", "Monte"): pon(lee("crotal_D6"), dice("s8", w) - (0.42 if w == "Monte" else 0.12), -23)
    p = dice("s8", "permiten"); cambio(p + 0.22, -18); [pon(rebote(chirrido=True), p + t, -9) for t in (0.3, 1.0, 1.7)]; l = dice("s8", "plazas"); cambio(l, -18); pon(lee("selva"), l - 0.4, -12, dur=3.4, entra=0.5, sale=0.8); [pon(rebote(0.028, 12, sem=9 + k), l + t, -13) for k, t in enumerate((0.7, 1.6))]; b = dice("s8", "abriendo"); cambio(b, -17); [pon(rebote(0.07, sem=20 + k), b + t, -13) for k, t in enumerate((0.9, 2.0, 3.1))]
    # 9
    c = dice("s9", "cine"); pon(proyector(1.4), c - 0.35, -21, 0.3, entra=0.25, sale=0.4); pon(lee("pagina"), dice("s9", "literatura") + 0.1, -17, -0.2); cambio(dice("s9", "música"), -17); cambio(dice("s9", "Las"), -18); ta = dice("s9", "también", 2); pon(lee("sube"), ta - 2.18, -17); pon(lee("cine"), ta - 0.53, -15); pon(lee("publico"), ta, -27, entra=0.8, sale=2.0)
    z = fin["s9"]; pon(lee("platillo"), z - 4.75, -17); pon(lee("bombo"), z, -5); pon(lee("golpe"), z, -12, dur=5, sale=3); pon(lee("cuenco_D3"), z + 0.05, -13); m = z + 2.95; pon(lee("aliento"), m - 1.37, -18); pon(lee("bombo"), m, -8); [pon(lee(f"crotal_{n}"), m + 0.1 + k * 0.14, -21, -0.3 + 0.3 * k) for k, n in enumerate(("D6", "F6", "A6")[::2])]


# nivel de la música en cada sección, en LUFS y sin contar la atenuación bajo la voz
NIVEL = dict(s1=-19.0, s2=-22.0, s3=-24.0, s4=-19.5, s5=-20.0, s6=-19.5, s7=-17.5, s8=-23.5, s9=-19.0, cierre=-19.5)
PISTAS = dict(orquesta=2.0, teclas=-1.0, bajo=-3.0, bateria=0.0, antiguos=-4.0, sintes=-5.0, guitarras=-7.0)


def sala(x, cola=1.5, corte=5200, sem=1):
    r = np.random.default_rng(sem); t = np.arange(int(cola * 1.8 * SR)) / SR; ir = filtra(r.standard_normal((len(t), 2)) * np.exp(-t / (cola / 6.9 * 2))[:, None], corte, o=1); ir[: int(0.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); return np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1).astype(np.float32)


def musica():
    m = {}
    for k, g in PISTAS.items():
        x, sr = sf.read(R / f"audio-src/musica/{k}.wav", dtype="float32"); assert sr == SR; x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]; m[k] = x
        ref = np.sqrt((x[np.abs(x).max(1) > 1e-3] ** 2).mean()); m[k] = x * (0.12 / ref) * db(g)
    b = m["bateria"]; e = envolvente(b.mean(1), 0.002, 0.09)[:, None]; b = b * np.where(e > 0.10, (np.maximum(e, 1e-6) / 0.10) ** -0.45, 1) * db(2.5); m["bateria"] = np.tanh(b * 1.4) / 1.4
    m["bajo"] = 0.6 * filtra(m["bajo"], 220) + 0.55 * np.tanh(4 * filtra(m["bajo"], [180, 2600], "band")) * 0.35
    x = sum(m.values()) + 0.34 * sala(m["antiguos"], 2.6) + 0.10 * sala(m["bateria"] + 0.5 * m["guitarras"], 0.9, 6500, 2) + 0.16 * sala(m["sintes"] + m["teclas"], 1.8, 4500, 3)
    x = filtra(x, 32, "high"); med = pyln.Meter(SR); g = np.zeros(N); t = np.arange(N) / SR
    puntos = []
    for k, v in ESC.items():
        i, j = int(v["ini"] * SR), min(N, int(v["fin"] * SR)); l = med.integrated_loudness(x[i:j].astype(np.float64)); puntos += [(v["ini"] + 0.12, NIVEL[k] - l), (v["fin"] - 0.12, NIVEL[k] - l)]; print(f"  música {k}: {l:.1f} -> {NIVEL[k]} LUFS")
    g = np.interp(t, *zip(*puntos)); return (x * db(g)[:, None]).astype(np.float32)


def main():
    v, _ = sf.read(R / "audio-src/narracion.wav", dtype="float32"); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = filtra(v, 75, "high"); v = v + 0.12 * filtra(v, [2400, 5200], "band", 1)
    env = envolvente(v, 0.008, 0.12); um = 0.10; v *= np.where(env > um, (np.maximum(env, 1e-6) / um) ** (1 / 2.4 - 1), 1).astype(np.float32); v *= 0.5 / np.abs(v).max()      # compresión 2.4:1
    s = signal.sosfiltfilt(signal.butter(2, [4800, 10500], "band", fs=SR, output="sos"), v).astype(np.float32); es = envolvente(s, 0.002, 0.045); us = 0.026; v = v - s * (1 - np.where(es > us, (np.maximum(es, 1e-6) / us) ** -0.62, 1).astype(np.float32))      # atenuación de eses
    med = pyln.Meter(SR); V = np.stack([v, v], 1); V *= db(-14.6 - med.integrated_loudness(V.astype(np.float64))); mu = musica(); e = Pista(); efectos(e); e.x = e.x + 0.22 * sala(e.x, 2.0)
    # bajo la voz la música cede en tres bandas: poco en graves, más donde se entiende la palabra
    act = np.clip(envolvente(v, 0.03, 0.42) / 0.05, 0, 1)[:, None]; gra = signal.sosfiltfilt(signal.butter(2, 220, fs=SR, output="sos"), mu, axis=0).astype(np.float32); agu = signal.sosfiltfilt(signal.butter(2, 6000, "high", fs=SR, output="sos"), mu, axis=0).astype(np.float32); med_ = mu - gra - agu
    mu = gra * (1 - act * (1 - db(-6.0))) + med_ * (1 - act * (1 - db(-10.5))) + agu * (1 - act * (1 - db(-7.5))); ef = e.x * (1 - act * (1 - db(-5))) * db(1)
    st = {"narracion": V, "musica": mu, "efectos": ef}; fin = np.ones(N, np.float32); k = int(0.8 * SR); fin[-k:] = np.linspace(1, 0, k) ** 1.5
    mez = sum(st.values()) * fin[:, None]; (R / "public/audio").mkdir(exist_ok=True); sal, tmp, g = R / "public/audio/mezcla.flac", R / "audio-src/tmp.wav", 0.0
    for _ in range(4):
        sf.write(tmp, mez * db(g), SR, subtype="FLOAT"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", "aresample=192000,alimiter=limit=0.84:attack=3:release=70:level=false,aresample=48000", "-c:a", "flac", "-sample_fmt", "s16", str(sal)], check=True)
        I, tp = mide(sal)
        if abs(I + 14) < 0.15: break
        g += -14 - I
    tmp.unlink(); (R / "audio-src/stems").mkdir(exist_ok=True)
    for k2, x in st.items(): sf.write(R / f"audio-src/stems/{k2}.flac", np.clip(x * fin[:, None] * db(g), -1, 1), SR)
    habla = act[:, 0] > 0.6; rms = lambda x, q=habla: 20 * np.log10(np.sqrt((x[q] ** 2).mean()) + 1e-9)
    print(f"mezcla: {I:.1f} LUFS, pico {tp:.1f} dBTP, ganancia {g:.1f} dB")
    t = np.arange(N) / SR
    for k2, q in ESC.items():
        z = habla & (t >= q["ini"]) & (t < q["fin"])
        if z.sum() > SR: print(f"  {k2}: voz {rms(V, z):.1f} dB, música {rms(mu, z):.1f}, efectos {rms(ef, z):.1f}, ventaja de la voz {rms(V, z) - rms(mu + ef, z):.1f} dB")


if __name__ == "__main__":
    main()
