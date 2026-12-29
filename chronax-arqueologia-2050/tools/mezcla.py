"""Efectos y mezcla del documental, sincronizados con src/data/timeline.json.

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
TM = {x["id"]: x for x in json.loads((R / "src/data/tomas.json").read_text())}
T = lambda k: TM[k]["ini"]
PISTAS = {"orquesta": 0, "teclas": -4, "antiguos": -5, "sintes": -4.5}
NIVEL = {"s1": -18.5, "s2": -18, "s3": -19, "s4": -19.5, "s5": -18, "s6": -17.5, "s7": -19.5, "s8": -19, "s9": -17.5, "cierre": -15.5}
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


def cepillo(n, paso=0.34, sem=0):
    """Pasadas de brocha sobre tierra."""
    r = np.random.default_rng(sem); y = np.zeros(int((n * paso + 0.3) * SR), np.float32)
    for k in range(n): L = int(r.uniform(0.2, 0.28) * SR); t = np.linspace(0, 1, L); i = int((k * paso + r.uniform(0, 0.04)) * SR); y[i:i + L] += (filtra(r.standard_normal(L), [1500, 8500], "band") * np.sin(np.pi * t) ** 1.4 * r.uniform(0.6, 1)).astype(np.float32)
    return y * 0.5


def barrido(d, a=300, b=2600, sem=0):
    """Haz de escaneo: ruido filtrado que sube, con un tono tenue."""
    r = np.random.default_rng(sem); t = np.arange(int(d * SR)) / SR; f = a * (b / a) ** (t / d); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.10 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.05; n = filtra(r.standard_normal(len(t)), [900, 7000], "band") * 0.10; return ((y + n * (0.4 + 0.6 * t / d)) * np.sin(np.pi * t / d) ** 0.8).astype(np.float32)


def efectos(e):
    pon = e.pon; r = np.random.default_rng(5); fi = lambda k: TM[k]["fin"]
    def cama(k, a, b, g, pan=0.0, en=0.8, sa=1.0): pon(bucle(k, b - a), a, g, pan, en, sa)
    def ui(k, t, g=-20, pan=0.0): pon(lee(k), t, g, pan)
    # 1. De 1906 a 2050
    pon(lee("obturador2"), 0.02, -9); cama("viento", 0, 21.3, -27, 0, 1.5, 1.5); dur = 3.0
    for k in range(25): t = 0.55 + dur * (1 - (1 - k / 24) ** 1.55); ui("tic", t, -21 + 5 * k / 24, 0.35 * (-1) ** k)
    pon(lee("cuenco_A3"), 3.55, -20); pon(lee("aire_largo"), T("teo_vuelo") - 0.35, -14); ui("dato", T("arqueologa") + 0.1, -25); pon(barrido(1.3, 260, 1500, 1), T("holograma"), -15); pon(lee("aire_suave"), T("teo_calzada") - 0.2, -15); pon(barrido(1.9, 400, 2400, 2), T("teo_calzada"), -17)
    for k in range(8): ui("ui1" if k % 2 else "ui3", T("red1") + 0.3 + 0.42 * k, -19, r.uniform(-0.6, 0.6))
    pon(lee("obturador"), T("excava"), -11); pon(cepillo(4, 0.36, 3), T("excava") + 0.2, -19, 0.2); pon(lee("sube"), 17.2 - len(lee("sube")) / SR, -14); pon(lee("platillo"), 17.2 - len(lee("platillo")) / SR, -14); pon(lee("golpe"), 17.2, -6); pon(lee("ancho"), 17.2, -11)
    # 2. LiDAR
    pon(lee("avion"), T("avion") - 0.5, -10, -0.2, 0.8, 1.2); cama("selva", T("avion") - 0.2, T("mapa_tab") + 0.4, -21); cama("ramas", T("avion"), T("mapa_tab"), -26, 0.3)
    for k in range(34): ui("ui2" if k % 3 else "ui1", T("pulsos") + 0.1 + k * 0.088 + r.uniform(0, 0.03), -24 + r.uniform(-3, 2), r.uniform(-0.8, 0.8))
    pon(barrido(2.4, 200, 1700, 3), T("pulsos") + 2.6, -15); pon(lee("aire_grave"), T("pulsos") + 3.0, -14)
    for k, g in (("mapa_tab", -13), ("mapa_cam", -15)): pon(lee("aire_suave"), T(k) - 0.15, g); ui("brillo", T(k) + 0.45, -24)
    pon(lee("obturador"), T("aguada"), -14); cama("bosque", T("aguada"), T("aguada") + 2.2, -24, 0, 0.2, 0.6); pon(barrido(1.0, 300, 2000, 4), T("aguada") + 1.5, -17); [ui("ui3", T("aguada") + q, -19, p) for q, p in ((2.6, -0.3), (3.2, 0.3), (3.8, 0))]
    pon(barrido(1.5, 300, 1500, 5), T("ocomtun"), -18); pon(lee("obturador"), T("valeriana"), -15); [ui("ui1", T("valeriana") + 0.3 + 0.25 * k, -20, 0.4 * (-1) ** k) for k in range(4)]; pon(lee("aire_largo"), T("paisaje") - 0.4, -13); pon(barrido(2.6, 180, 1500, 6), T("paisaje") + 0.3, -17)
    # 3. Inteligencia artificial
    cama("zumbido", T("trazo"), T("campo"), -34); pon(lee("enciende"), T("trazo") + 0.05, -20)
    for k in range(16): ui(("ui1", "ui2", "ui4")[k % 3], T("trazo") + 0.4 + 0.22 * k, -21, r.uniform(-0.7, 0.7))
    pon(barrido(4.6, 220, 1300, 7), T("detecta") + 0.3, -19)
    for k in range(20): ui("ui3", T("detecta") + 0.6 + 0.24 * k, -21, r.uniform(-0.7, 0.7))
    pon(lee("obturador"), T("tiestos"), -14); [pon(ritmo(lee("ceramica"), q), T("tiestos") + t, -17, p) for t, q, p in ((0.5, 1.1, -0.3), (1.5, 0.92, 0.3), (2.7, 1.25, 0))]; [ui("clic", T("ceramica") + 0.2 * k, -20, 0.5 * (-1) ** k) for k in range(9)]
    for k in range(12): ui("ui4", T("bases") + 0.1 + 0.13 * k, -20 + 0.3 * k, r.uniform(-0.7, 0.7))
    pon(lee("aire_grave"), T("bases") + 1.7, -17); cama("bosque", T("campo") - 0.3, fi("campo"), -22); pon(cepillo(9, 0.62, 5), T("campo") + 0.4, -19, 0.15); pon(lee("grava"), T("campo") + 3.0, -21, -0.3)
    # 4. Laboratorio
    cama("zumbido", T("laboratorio"), fi("adn2"), -30, 0, 0.6, 1.0); pon(lee("vidrio2"), T("laboratorio") + 0.5, -18, -0.3); pon(lee("vidrio"), T("laboratorio") + 1.6, -19, 0.3); pon(lee("gota"), T("laboratorio") + 2.4, -17); pon(lee("aire_largo"), T("adn") - 0.4, -15); [pon(lee("crotal_A6"), T("adn") + t, -30, p) for t, p in ((1.0, -0.4), (3.2, 0.4), (5.6, 0))]
    pon(lee("viento")[: 3 * SR], T("chichen"), -24, 0, 0.3, 1.0); [ui("ui1", T("isotopos") + 0.2 + 0.2 * k, -21, 0.5 * (-1) ** k) for k in range(8)]; pon(lee("vidrio"), T("obsidiana") + 0.3, -16); pon(barrido(1.6, 500, 3200, 8), T("obsidiana") + 0.9, -19); pon(lee("aire_suave"), T("intercambio") - 0.15, -15); [ui("ui3", T("intercambio") + q, -19) for q in (0.3, 1.5)]
    pon(lee("vidrio2"), T("equipo") + 1.0, -20, 0.3); pon(lee("papel"), T("equipo") + 2.4, -22, -0.3); pon(lee("aire_largo"), T("adn2") - 0.3, -16)
    # 5. Redes
    cama("viento", T("quemada"), T("areas") + 1, -20); pon(lee("grava"), T("quemada") + 0.6, -20, 0.2); pon(lee("aire_grave"), T("areas") - 0.2, -14); [pon(lee("cuenco_" + n), T("areas") + t, -23, p) for t, n, p in ((4.8, "D3", 0.2), (5.7, "A3", 0), (6.6, "D3", -0.2))]; pon(lee("aliento"), T("areas") + 7.6, -17); pon(lee("aire_largo"), T("areas") + 8.4, -15)
    for k in range(16): ui("ui1" if k % 2 else "ui3", T("areas") + 9.7 + 0.18 * k, -23, r.uniform(-0.7, 0.7))
    cama("ramas", T("centro"), T("redes") + 0.5, -21); [pon(lee("obturador"), T(k), -16) for k in ("centro", "occidente", "norte")]; pon(lee("aire_largo"), T("redes") - 0.3, -13)
    # 6. Mundos virtuales
    pon(lee("obturador"), T("digital"), -14); pon(barrido(2.6, 200, 2600, 9), T("digital") + 0.9, -15); pon(lee("sube"), T("teo_aereo") + 0.2, -18); pon(barrido(3.2, 160, 1800, 10), T("teo_aereo") + 0.4, -16); cama("bosque", T("tingambato"), T("teo_ra"), -23); ui("enciende", T("teo_ra") + 0.6, -20); pon(lee("aire_largo"), T("teo_ra") + 1.0, -14); pon(barrido(1.8, 260, 2100, 11), T("teo_ra") + 0.9, -17); cama("gente", T("teo_ra") + 1.0, T("galeria"), -33)
    [ui("brillo", T("galeria") + 0.2 + q, -25, p) for q, p in ((0, -0.3), (1.0, 0.3))]; pon(lee("juego"), T("juego") + 0.05, -20); [ui("ui4", T("juego") + 0.5 + 0.25 * k, -18) for k in range(5)]; cama("gente", T("estudiantes"), fi("estudiantes"), -24, 0, 0.2, 0.6)
    # 7. Comunidades
    cama("bosque", T("barro"), fi("taller"), -23, 0, 0.8, 1.2); pon(lee("grava"), T("barro") + 0.7, -18, 0.3); pon(lee("tierra"), T("barro") + 2.0, -19, -0.3); cama("ramas", T("ekbalam"), T("comunidad"), -23); [pon(lee("madera"), T("comunidad") + t, -21, p) for t, p in ((1.0, 0.2), (3.4, -0.2))]; cama("gente", T("comunidad"), T("topografa"), -32); ui("ui3", T("topografa") + 0.7, -18); ui("ui1", T("topografa") + 1.3, -18); pon(lee("papel"), T("taller") + 0.5, -18); cama("gente", T("taller"), fi("taller"), -28, 0, 0.3, 0.8)
    # 8. Riesgos
    cama("viento", T("erosion"), T("ciudad") + 0.4, -12, 0, 1.0, 0.8); [pon(ritmo(lee("piedra"), q), T("erosion") + t, -20, p) for t, q, p in ((1.8, 0.8, -0.3), (3.1, 0.7, 0.3), (4.4, 0.9, 0))]; cama("ciudad", T("ciudad") - 0.2, T("saqueo") + 0.3, -12, 0, 0.4, 0.5); pon(lee("aire_pesado"), T("ciudad") + 0.8, -16); pon(lee("baja"), T("saqueo"), -12); [(pon(lee("tierra"), T("saqueo") + 0.7 + 0.42 * k, -15, 0.4 * (-1) ** k), pon(ritmo(lee("grava"), 1.2), T("saqueo") + 0.9 + 0.42 * k, -23, -0.3 * (-1) ** k)) for k in range(6)]
    cama("viento", T("sierra1"), T("restauradora"), -19, 0, 0.6, 1.0); pon(lee("gota"), T("sierra1") + 1.2, -20, 0.4); pon(lee("gota"), T("sierra2") + 1.6, -22, -0.4); pon(lee("cuenco_D3"), T("sierra1") + 0.1, -20); pon(cepillo(5, 0.5, 9), T("restauradora") + 0.3, -20); pon(lee("obturador2"), T("restauradora") + 2.1, -17); pon(barrido(2.2, 260, 2200, 12), T("panel") + 0.5, -16); [ui("ui1", T("panel") + 0.7 + 0.25 * k, -21, 0.4 * (-1) ** k) for k in range(6)]
    # 9. Final
    cama("viento", T("atardecer"), T("antes"), -22); cama("grillos", T("atardecer"), T("antes"), -26); pon(lee("obturador"), T("antes"), -12); pon(lee("obturador"), T("antes") + 1.45, -13); pon(lee("aire_suave"), T("ahora") - 0.2, -15); pon(lee("aire_largo"), T("aerea") - 0.3, -14); cama("viento", T("aerea"), T("cierre"), -23); z = ESC["cierre"]["ini"] + 0.28
    pon(lee("sube"), z - len(lee("sube")) / SR, -12); pon(lee("platillo"), z - len(lee("platillo")) / SR, -12); pon(lee("golpe2"), z, -7); pon(lee("ancho"), z, -9); pon(lee("gong"), z, -20); pon(lee("cuenco_D3"), z + 0.4, -18); [pon(lee(f"crotal_{n}"), z + t, -27, p) for t, n, p in ((1.7, "A6", -0.4), (2.4, "D6", 0.4))]


def sala(x, cola=1.5, corte=5200, sem=1):
    r = np.random.default_rng(sem); t = np.arange(int(cola * 1.8 * SR)) / SR; ir = filtra(r.standard_normal((len(t), 2)) * np.exp(-t / (cola / 6.9 * 2))[:, None], corte, o=1); ir[: int(0.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); return np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1).astype(np.float32)


def musica():
    m = {}
    for k, g in PISTAS.items():
        x, sr = sf.read(R / f"audio-src/musica/{k}.wav", dtype="float32"); assert sr == SR; x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]; m[k] = x
        ref = np.sqrt((x[np.abs(x).max(1) > 1e-3] ** 2).mean()); m[k] = x * (0.12 / ref) * db(g)
    x = sum(m.values()) + 0.34 * sala(m["antiguos"], 2.6) + 0.16 * sala(m["sintes"] + m["teclas"], 1.8, 4500, 3)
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
    mu = gra * (1 - act * (1 - db(-6.0))) + med_ * (1 - act * (1 - db(-10.5))) + agu * (1 - act * (1 - db(-7.5))); ef = e.x * (1 - act * (1 - db(-3))) * db(6.5)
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
