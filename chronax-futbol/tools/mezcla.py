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


def tribuna(d, sem=0, brillo=5200):
    """Rugido de estadio: varias capas de afición a distinta velocidad, sin que se distinga una voz suelta."""
    r = np.random.default_rng(sem); y = sum(np.roll(ritmo(bucle("grada", d * k + 1), k), int(r.integers(0, int(d * SR))))[: int(d * SR)] for k in (0.58, 0.7, 0.84, 1.0)); n = r.standard_normal(int(d * SR)).astype(np.float32); return filtra(y * 0.5 + 0.10 * filtra(n, [250, 2200], "band"), brillo)


def arenilla(d, sem=0):
    """Grano de piedra que se desprende."""
    r = np.random.default_rng(sem); t = np.arange(int(d * SR)) / SR; y = filtra(r.standard_normal(len(t)), [1800, 9000], "band") * (r.random(len(t)) > 0.55) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.2; return (y * 0.4).astype(np.float32)


def roce(d, sem=0):
    """Losa de piedra que gira: fricción grave con pulsos irregulares."""
    r = np.random.default_rng(sem); t = np.arange(int(d * SR)) / SR; m = np.interp(t, np.linspace(0, d, int(d * 7) + 2), r.uniform(0.25, 1, int(d * 7) + 2)); return (filtra(r.standard_normal(len(t)), [70, 620], "band") * m * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6 * 0.9).astype(np.float32)


def efectos(e):
    ini = {k: v["ini"] for k, v in ESC.items()}; fin = {k: v["fin"] for k, v in ESC.items()}; pon = e.pon
    def cambio(t, g=-18, grave=False, pan=0.0): pon(lee("aire_largo" if grave else "aire_grave"), t - (1.3 if grave else 0.4), g, pan)
    def foto(t, g=-17, pan=0.0): pon(lee("obturador"), t, g, pan)
    def pat(t, g=-10, pan=0.0, k=1.0): pon(ritmo(lee("patada"), k), t, g, pan)
    def pita(t, g=-20, pan=0.3): pon(lee("silbato"), t, g, pan)
    for k in ("s2", "s3", "s4", "s5", "s6", "s7", "s8"): cambio(ini[k], -16, True); pon(lee("corte"), ini[k] - 0.12, -19)
    # 1: estadio, archivo, afición y piedra
    d, h, el = dice("s1", "Desde"), dice("s1", "hasta"), dice("s1", "el", 2)
    pon(tribuna(d + 1.0, 1), 0, -17, entra=0.05, sale=1.2); pon(lee("amplio"), 0.02, -13); pita(0.35, -17); pon(lee("aplauso"), 0, -25, entra=0.2, sale=2); cambio(d - 0.1); [foto(d + 0.02 + 0.26 * k, -14, (0, -0.4, 0.4)[k]) for k in range(3)]; cambio(h - 0.1); pon(tribuna(el - h + 1.2, 2), h - 0.3, -18, entra=0.4, sale=0.8); [pon(lee("bandera"), h + 0.2 + 0.8 * k, -17, -0.3 + 0.6 * (k % 2)) for k in range(3)]
    cambio(el - 0.1, -16); pon(roce(2.6, 3), el, -17); pon(lee("sub"), el, -17); m = el + 0.42 * (fin["s1"] - el); pon(arenilla(1.8, 4), m, -21); pon(lee("piedra"), m + 0.1, -20, 0.2); pon(lee("destello"), m + 1.0, -22, 0.2); pon(lee("tela"), m + 1.3, -16)
    # 2: museo, canchas, partido, relieve y ulama
    la, de, re, tr = dice("s2", "las"), dice("s2", "del"), dice("s2", "representan"), dice("s2", "tradición")
    [pon(lee("aparece"), ini["s2"] - 0.05 + 0.16 * k, -19, -0.4 + 0.27 * k) for k in range(4)]; [(pon(lee("desliza"), t - 0.1, -18, p), pon(lee("aparece"), t + 0.35, -20, p)) for t, p in ((la - 0.1, -0.3), (la + 0.65, 0.3), (la + 1.47, -0.3))]; cambio(la - 0.1); pon(bucle("selva", re - la + 0.6), la - 0.3, -25, entra=0.5, sale=0.6)
    cambio(de - 0.1, -15); n0 = int(np.ceil((de - 0.1) / 0.95)); [(pon(ritmo(lee("bote"), 0.62), 0.95 * k, -12, 0.35 * (-1) ** k), pon(ritmo(lee("tierra"), 1.2), 0.95 * k + 0.02, -21, 0.35 * (-1) ** k), pon(lee("grava"), 0.95 * k + 0.45, -25, -0.3 * (-1) ** k)) for k in range(n0, int(re / 0.95) + 1)]; mur = tribuna(re - de + 0.6, 7, 1500); pon(mur, de - 0.2, -27, entra=0.5, sale=0.5)
    cambio(re - 0.1); pon(roce(tr - re, 5), re, -21); pon(lee("viento")[: int(3 * SR)], re, -29, sale=1); cambio(tr - 0.1); [pon(ritmo(lee("bote"), 0.7), tr + 0.35 + 0.9 * k, -14, 0.3 * (-1) ** k) for k in range(3)]; pon(bucle("calle", fin["s2"] - tr), tr, -31, entra=0.3, sale=0.4)
    # 3: uniformes
    j, co, q, qz, pa, so = dice("s3", "es"), dice("s3", "inspirado"), dice("s3", "los", 2), dice("s3", "entre"), dice("s3", "Para"), dice("s3", "la", 4)
    foto(ini["s3"] + 0.25, -15); cambio(j - 0.1); pon(lee("tela"), j, -15); pon(lee("destello"), j + 0.2, -20, 0.3); cambio(co - 0.1); pon(lee("pasa"), co + 0.0, -17); pon(roce(1.6, 8), co + 0.5, -20); [(pon(lee("chispa"), dice("s3", "Piedra") - 0.1 + t, -25, p), pon(lee("aparece"), dice("s3", "Piedra") - 0.1 + t, -21, p)) for t, p in ((0, 0), (0.35, -0.4), (0.6, 0.4))]
    cambio(q - 0.1); pon(tribuna(3.2, 9), q - 0.2, -21, entra=0.4, sale=0.9); pat(q + 0.45, -9, -0.3); pat(q + 1.0, -11, 0.3); pita(q + 1.5, -21); pon(lee("desliza"), dice("s3", "retomaron") - 0.1, -16); pon(lee("tela"), dice("s3", "retomaron") + 0.2, -16); cambio(qz - 0.1, -15); pon(lee("sub"), qz, -17); pon(roce(2.0, 11), qz + 0.1, -20); pon(lee("viento")[: int(3 * SR)], qz, -27, sale=1)
    cambio(pa - 0.1); pon(tribuna(so - pa + 0.6, 12), pa - 0.2, -21, entra=0.4, sale=0.6); pon(bucle("calle", so - pa + 0.4), pa - 0.1, -26, entra=0.3, sale=0.5); cambio(so - 0.1, -15); pon(roce(2.4, 13), so, -20); pon(lee("destello"), so + 0.3, -20); [pon(lee("chispa"), dice("s3", w) - 0.1, -24, p) for w, p in (("volvió", -0.3), ("destacado", 0.3))]
    # 4: clubes
    xo, iN, pu, am, al, k1, k2 = dice("s4", "Los", 2), dice("s4", "elementos"), dice("s4", "Pumas"), dice("s4", "el"), dice("s4", "mientras"), dice("s4", "recuperó") - 0.1, dice("s4", "semejantes") - 0.15
    [pon(lee("aparece"), ini["s4"] - 0.05 + 0.13 * k, -20 + (k % 3), 0.5 * np.sin(k * 2.1)) for k in range(12)]; pat(ini["s4"] + 0.1, -9); cambio(xo - 0.1, -15); pon(tribuna(iN - xo + 0.7, 14), xo - 0.2, -19, entra=0.3, sale=0.6); pita(xo + 0.5, -21, -0.3); pat(xo + 0.9, -11, 0.3); cambio(iN - 0.1, -15); pon(lee("gong"), iN - 0.05, -21, dur=3.2, sale=2); pon(lee("sub"), iN, -17); pon(roce(1.8, 15), iN + 0.2, -22)
    cambio(pu - 0.1, -15); pon(lee("tela"), pu + 0.2, -16); pon(arenilla(1.2, 16), dice("s4", "iconografía") - 0.1, -24); pon(lee("destello"), dice("s4", "iconografía") - 0.05, -19); cambio(am - 0.1, -15); pat(am + 0.35, -8, 0.3); pon(tribuna(al - am + 0.4, 17), am - 0.1, -23, entra=0.4, sale=0.5); pon(lee("aparece"), dice("s4", "motivos"), -17, -0.3); cambio(al - 0.1, -15)
    r = np.random.default_rng(18); [pon(ritmo(lee("piedra"), r.uniform(1.3, 1.9)), k1 - 0.45 + 0.085 * k, -25, r.uniform(-0.6, 0.6), dur=0.25, sale=0.1) for k in range(16)]; pon(lee("tela"), k2 + 0.2, -14); pon(lee("destello"), k2 + 0.4, -19)
    # 5: obra, Mundial, Ciudad Universitaria y mural
    ev, mi, cn, d1, se, ma = dice("s5", "evoca"), dice("s5", "mientras"), dice("s5", "conserva"), dice("s5", "de"), dice("s5", "la", 2), dice("s5", "y"); a = ini["s5"]
    pon(bucle("viento", ev - a), a - 0.2, -25, entra=0.5, sale=0.6); [pon(lee("martillo"), a + 0.3 + 1.1 * k, -19, -0.5 + 0.5 * k, dur=1.1, sale=0.2) for k in range(3)]; pon(lee("yunque"), a + 0.9, -24, 0.5); pon(lee("metal"), a + 1.9, -23, -0.4); pon(lee("taladro"), a + 0.4, -31, 0.4, entra=0.3, sale=0.8); [pon(ritmo(lee("golpe"), 1.0 + 0.1 * k), a + 0.5 + 0.55 * k, -23, 0.3 * (-1) ** k, dur=1.2, sale=0.8) for k in range(5)]; pon(tribuna(ev - a, 19), a + 1.7, -23, entra=1.2, sale=0.4)
    cambio(ev - 0.1); pon(tribuna(mi - ev + 0.6, 20), ev - 0.2, -20, entra=0.2, sale=0.5); [foto(ev + 0.05 + 0.2 * k, -15, (0, -0.4, 0.4)[k]) for k in range(3)]; cambio(mi - 0.1, -15); pon(bucle("viento", d1 - mi + 0.5), mi - 0.2, -23, entra=0.3, sale=0.5); pon(lee("pasa"), cn - 0.3, -18); cambio(d1 - 0.1); [pon(ritmo(lee("piedra"), 1.6), d1 + 0.2 + 0.4 * k, -27, 0.3 * (-1) ** k, dur=0.3, sale=0.1) for k in range(3)]; cambio(se - 0.1, -15); pon(roce(2.0, 21), se, -20); pon(lee("sub"), se, -19); cambio(ma - 0.1); pon(lee("chispa"), dice("s5", "maíz") - 0.1, -24); [pon(lee("grava"), dice("s5", "maíz") + 0.1 * k, -27, -0.3 + 0.1 * k) for k in range(6)]
    # 6: balones
    az, gr, lo, ar, ju = dice("s6", "El"), dice("s6", "presentó"), dice("s6", "mientras"), dice("s6", "imágenes"), dice("s6", "juego") - 0.1; a = ini["s6"]
    [pon(lee("bote"), a + 0.25 + q, -13, p) for q, p in ((0, -0.4), (0.55, 0.4), (1.0, -0.2), (1.35, 0.3), (1.6, 0))]; pon(ritmo(lee("bote"), 0.55), dice("s6", "referencias") + 0.3, -11); cambio(az - 0.1, -15); pat(az - 0.02, -6); pon(lee("pasa"), az, -16); pon(tribuna(gr - az, 22), az - 0.1, -18, entra=0.2, sale=0.8); pita(dice("s6", "Mundial") - 0.3, -20, -0.3); foto(dice("s6", "Mundial"), -17, 0.4)
    cambio(gr - 0.1); pon(lee("destello"), gr + 0.1, -20); pon(lee("aparece"), dice("s6", "inspiración"), -16); pon(roce(1.0, 23), dice("s6", "inspiración") - 0.3, -23); cambio(lo - 0.1, -15); pat(lo - 0.02, -7); pon(lee("pasa"), lo, -17, 0.2); pon(tribuna(ar - lo, 24), lo, -23, entra=0.3, sale=0.6); cambio(ar - 0.1); pat(ju - 0.05, -7, -0.1, 0.85); pon(lee("pasa"), ju, -14); pon(lee("piedra"), ju + 0.55, -24); pon(tribuna(fin["s6"] - ju, 25), ju + 0.5, -17, entra=0.25, sale=0.6)
    # 7: afición, escudos, mercado y diversidad
    cm, tb, si, dj, ln = dice("s7", "cómo"), dice("s7", "también"), dice("s7", "Sin"), dice("s7", "dejando") - 0.1, dice("s7", "la"); a = ini["s7"]
    pon(tribuna(cm - a + 0.7, 26), a - 0.2, -17, entra=0.4, sale=0.7); [pon(lee("bandera"), a + 0.1 + 0.6 * k, -15, 0.3 * (-1) ** k) for k in range(3)]; cambio(cm - 0.1); [(pon(lee("aparece"), dice("s7", w) - 0.05, -16, p), pon(lee("tela"), dice("s7", w) + 0.05, -21, p)) for w, p in (("cómo", -0.4), ("patrimonio", 0.4), ("convierte", -0.4), ("símbolo", 0.4))]; cambio(tb - 0.1); pon(arenilla(1.0, 27), tb + 0.4, -20); pon(lee("caja"), dice("s7", "recurso") - 0.15, -17, 0.2); pon(lee("monedas"), dice("s7", "comercial") + 0.25, -22, -0.3)
    cambio(si - 0.1, -15); pon(lee("sub"), si, -16); pon(roce(2.5, 28), si + 0.1, -21); pon(lee("golpe"), dj, -18, dur=2.5, sale=1.8); [(pon(lee("aparece"), dice("s7", "frecuentemente") - 0.25 + 0.16 * k, -17, -0.5 + 0.25 * k), pon(lee(f"crotal_{('D6', 'F6', 'A6')[k % 3]}"), dice("s7", "frecuentemente") - 0.25 + 0.16 * k, -27, -0.5 + 0.25 * k, dur=1.6, sale=1)) for k in range(5)]; cambio(ln - 0.1, -15); pon(lee("viento")[: int(3.2 * SR)], ln - 0.1, -24, entra=0.3, sale=0.8); [pon(lee(f"crotal_{('D6', 'A6', 'F6')[k % 3]}"), ln + 0.05 + 0.29 * k, -26, -0.6 + 0.24 * k, dur=1.4, sale=0.9) for k in range(6)]
    # 8: piedra, balón, tribuna, cancha y estadio
    tm, pr, y, un, a, z = dice("s8", "también"), dice("s8", "para"), dice("s8", "Y"), dice("s8", "una"), ini["s8"], fin["s8"]
    pon(roce(2.8, 29), a, -19); pon(lee("cuenco_D3"), a, -20, dur=5, sale=3); pon(arenilla(1.6, 30), tm - 0.1, -19); pon(lee("piedra"), tm, -19); pon(lee("bote"), tm + 0.95, -13); pat(tm + 1.0, -14); cambio(pr - 0.1, -15); pon(tribuna(y - pr + 0.6, 31), pr - 0.2, -17, entra=0.4, sale=0.6); cambio(y - 0.1, -15); pon(ritmo(lee("bote"), 0.62), y + 0.45, -13, -0.2); pon(ritmo(lee("bote"), 0.62), y + 1.4, -13, 0.2); pon(bucle("viento", un - y), y, -26, entra=0.4, sale=0.5)
    pon(lee("tension"), z - 3.95, -21); pon(tribuna(z - un + 3.4, 32), un - 0.3, -14, entra=0.9, sale=2.6); pat(dice("s8", "cancha") - 0.1, -8); pita(dice("s8", "fútbol") + 0.1, -18, 0.2); cambio(un - 0.1, -14, True); pon(lee("sube"), z - 1.6, -20)
    # cierre
    pon(lee("amplio"), z, -10); pon(lee("bombo"), z, -8); pon(lee("aplauso"), z + 0.1, -25, entra=0.2, sale=2.5, dur=4); pon(lee("cuenco_D3"), z + 0.3, -20, dur=4.6, sale=2.5); [pon(lee(f"crotal_{n}"), z + 0.9 + k * 0.16, -25, -0.3 + 0.3 * k) for k, n in enumerate(("D6", "F6", "A6")) if n != "F6"]


# nivel de la música en cada sección, en LUFS y sin contar la atenuación bajo la voz
NIVEL = dict(s1=-17.5, s2=-19.0, s3=-16.3, s4=-17.5, s5=-17.5, s6=-17.5, s7=-18.2, s8=-15.5, cierre=-15.5)
PISTAS = dict(orquesta=1.5, metales=0.0, teclas=-2.0, bajo=-3.5, bateria=-4.5, antiguos=-4.5, sintes=-6.0)


def sala(x, cola=1.5, corte=5200, sem=1):
    r = np.random.default_rng(sem); t = np.arange(int(cola * 1.8 * SR)) / SR; ir = filtra(r.standard_normal((len(t), 2)) * np.exp(-t / (cola / 6.9 * 2))[:, None], corte, o=1); ir[: int(0.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); return np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1).astype(np.float32)


def musica():
    m = {}
    for k, g in PISTAS.items():
        x, sr = sf.read(R / f"audio-src/musica/{k}.wav", dtype="float32"); assert sr == SR; x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]; m[k] = x
        ref = np.sqrt((x[np.abs(x).max(1) > 1e-3] ** 2).mean()); m[k] = x * (0.12 / ref) * db(g)
    b = m["bateria"]; e = envolvente(b.mean(1), 0.002, 0.09)[:, None]; b = b * np.where(e > 0.10, (np.maximum(e, 1e-6) / 0.10) ** -0.45, 1) * db(2.5); m["bateria"] = np.tanh(b * 1.4) / 1.4
    m["bajo"] = 0.6 * filtra(m["bajo"], 220) + 0.55 * np.tanh(4 * filtra(m["bajo"], [180, 2600], "band")) * 0.35
    x = sum(m.values()) + 0.34 * sala(m["antiguos"], 2.6) + 0.10 * sala(m["bateria"], 0.9, 6500, 2) + 0.16 * sala(m["sintes"] + m["teclas"], 1.8, 4500, 3)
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
    mu = gra * (1 - act * (1 - db(-5.0))) + med_ * (1 - act * (1 - db(-9.2))) + agu * (1 - act * (1 - db(-7.5))); ef = e.x * (1 - act * (1 - db(-3))) * db(4)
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
