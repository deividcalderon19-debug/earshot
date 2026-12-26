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
ENCIENDE = 0.12      # el aparato de la primera escena (src/mundo/vistas/s1.ts)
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


def estatica(d, g=1.0, sem=0):
    """Nieve de televisor: ruido con zumbido de barrido a 60 Hz."""
    r = np.random.default_rng(sem); t = np.arange(int(d * SR)) / SR; y = filtra(r.standard_normal(len(t)), [900, 9000], "band") * (0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 60 * t))); return (y * 0.35 * g + 0.02 * np.sin(2 * np.pi * 120 * t)).astype(np.float32)


def linea(d):
    """Silbido tenue del cinescopio, desplazado a 7.8 kHz para que no moleste."""
    t = np.arange(int(d * SR)) / SR; return (0.05 * np.sin(2 * np.pi * 7867 * t) * np.clip(t / 0.4, 0, 1) + 0.03 * np.sin(2 * np.pi * 120 * t)).astype(np.float32)


def salto(sem=0):
    """Cambio de canal: golpe de selector y un instante de nieve."""
    y = np.zeros(int(0.42 * SR), np.float32); e = estatica(0.32, 1.0, sem) * np.linspace(1, 0, int(0.32 * SR)) ** 1.4; y[: len(e)] += e; r = np.random.default_rng(sem + 50); k = int(0.012 * SR); y[:k] += r.standard_normal(k).astype(np.float32) * np.exp(-np.arange(k) / SR / 0.002) * 0.7; return y


def cepillo(n, paso=0.28, sem=0):
    """Pasadas de brocha sobre tierra."""
    r = np.random.default_rng(sem); y = np.zeros(int((n * paso + 0.3) * SR), np.float32)
    for k in range(n): L = int(r.uniform(0.18, 0.24) * SR); t = np.linspace(0, 1, L); i = int((k * paso + r.uniform(0, 0.03)) * SR); y[i:i + L] += (filtra(r.standard_normal(L), [1500, 8500], "band") * np.sin(np.pi * t) ** 1.4 * r.uniform(0.6, 1)).astype(np.float32)
    return y * 0.5


def paladas(e, t, n, paso=0.62, g=-15, pan=0.0, sem=0):
    r = np.random.default_rng(sem)
    for k in range(n): q = t + k * paso + r.uniform(-0.04, 0.04); e.pon(ritmo(lee("pala"), r.uniform(0.75, 0.95)), q, g, pan); e.pon(ritmo(lee("tierra"), r.uniform(0.9, 1.15)), q + paso * 0.45, g - 3, pan + 0.15)


def efectos(e):
    ini = {k: v["ini"] for k, v in ESC.items()}; fin = {k: v["fin"] for k, v in ESC.items()}; pon = e.pon
    def cambio(t, g=-19, grave=False, pan=0.0): pon(lee("aire_largo" if grave else "aire_grave"), t - (1.3 if grave else 0.4), g, pan)
    def foto(t, g=-16, pan=0.0): pon(lee("obturador"), t, g, pan)
    for k in ("s2", "s3", "s4", "s5", "s6", "s7", "s8"): cambio(ini[k], -17, True); pon(salto(int(ini[k])), ini[k] - 0.06, -21)
    # 1: la sala; se enciende el aparato
    pon(bucle("cuarto", fin["s1"] + 0.6), 0, -20, sale=0.8); pon(bucle("grillos", fin["s1"]), 0, -33, 0.4, sale=1.0); pon(lee("perilla"), ENCIENDE - 0.12, -9, -0.1); pon(lee("bombo"), ENCIENDE, -12); pon(estatica(0.9, 1, 1), ENCIENDE + 0.05, -17, sale=0.8); pon(linea(fin["s1"] - ENCIENDE), ENCIENDE + 0.2, -30, sale=0.4)
    for w in ("papel", "conocemos", "nuestro"): pon(salto(len(w)), dice("s1", w) - 0.1, -23)
    # 2: camión, lluvia y prensa
    o, m, d, l, p = dice("s2", "acontecimientos"), dice("s2", "traslado"), dice("s2", "desde"), dice("s2", "acontecimiento"), dice("s2", "protagonista")
    pon(bucle("calle", 4.0), ini["s2"], -29, entra=0.4, sale=0.8); pon(lee("interruptor"), ini["s2"] + 0.3, -20, dur=1.6, sale=0.8); foto(o - 0.05, -14, -0.3); foto(dice("s2", "emblemáticos") + 0.15, -14, 0.3); cambio(m - 0.2, -18); pon(bucle("campo", 3.8), m - 0.3, -24, entra=0.4, sale=0.8); pon(lee("cadena"), m, -19, 0.3); pon(lee("madera"), m + 0.8, -17, -0.3); pon(lee("metal"), m + 1.5, -25, 0.2, dur=2, sale=1); pon(ritmo(lee("bombo"), 0.7), m + 1.55, -9)
    t = np.arange(int((p - m + 0.4) * SR)) / SR; mo = filtra(np.random.default_rng(8).standard_normal(len(t)), 260) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 13.5 * t))) + 0.5 * np.sin(2 * np.pi * 40.5 * t + 1.3 * np.sin(2 * np.pi * 13.5 * t)); mo = np.tanh(1.6 * mo).astype(np.float32) * np.interp(t, [0, 1.5, d - m + 1, l - m, p - m, p - m + 0.4], [0.25, 0.4, 0.45, 0.9, 0.8, 0]).astype(np.float32); pon(filtra(mo, 900), m, -21)
    cambio(d - 0.1, -19); pon(lee("aire_suave"), dice("s2", "Coatlinchán"), -19, 0.4); pon(lee("crotal_D6"), dice("s2", "Coatlinchán") - 0.05, -25, 0.4); pon(lee("crotal_A6"), dice("s2", "Museo"), -25, -0.4)
    pon(bucle("lluvia", p - l + 1.0), l - 0.4, -17, entra=0.5, sale=0.8); pon(lee("trueno"), l - 0.5, -16, 0.2, dur=5, sale=2.5); pon(lee("publico"), l - 0.1, -25, entra=0.8, sale=1.2, dur=3.6); [foto(l + q, -18, s) for q, s in ((0.5, -0.5), (1.1, 0.4), (1.45, -0.1))]; pon(salto(9), p - 0.12, -17); pon(linea(fin["s2"] - p), p, -31, sale=0.3); pon(salto(3), dice("s2", "atención"), -22)
    # 3: la calle, el subsuelo y la prensa
    a, q, ci, la, si, di = ini["s3"], dice("s3", "encontraron"), dice("s3", "Ciudad"), dice("s3", "La", 4), dice("s3", "siguiera"), dice("s3", "dirigido")
    pon(bucle("calle", q - a + 0.6), a - 0.1, -19, entra=0.4, sale=0.8); pon(lee("auto"), a + 0.2, -24, -0.4, dur=4, sale=1.5); pon(lee("claxon"), a + 1.35, -29, 0.5); paladas(e, a + 1.6, 4, 0.60, -14, 0.1, 2); cambio(q - 0.1, -17); pon(lee("sub"), q - 0.1, -17); paladas(e, q + 0.2, 3, 0.75, -19, -0.2, 3); pon(cepillo(6, 0.30, 4), dice("s3", "Coyolxauhqui") - 0.7, -20, 0.2); pon(ritmo(lee("bombo"), 0.75), dice("s3", "Coyolxauhqui") + 0.1, -8)
    foto(ci - 0.1, -12); foto(ci + 0.55, -16, 0.4); [pon(lee("maquina"), la - 0.35 + k * 0.115 + 0.02 * (k % 3), -22, 0.35) for k in range(15)]; pon(lee("pagina"), la - 0.05, -14, -0.3); pon(salto(5), dice("s3", "televisiva") - 0.1, -19); [foto(la + q2, -19, s) for q2, s in ((1.5, -0.4), (2.2, 0.5))]; pon(lee("papel"), dice("s3", "conociera"), -17, 0.2)
    pon(lee("aliento"), si - 1.5, -19); cambio(si - 0.1, -16); pon(bucle("viento", di - si + 0.8), si - 0.2, -25, entra=0.4, sale=0.8); [pon(ritmo(lee("piedra"), 0.8 + 0.08 * k), si + 0.35 + k * 0.42, -24, -0.4 + 0.27 * k) for k in range(4)]; pon(lee("cuenco_D3"), si + 0.3, -21, dur=5, sale=3); foto(di - 0.1, -14)
    # 4: el aparato de los noventa, la aventura y el campo
    t0, en, f, c, s, sa = ini["s4"], dice("s4", "En"), dice("s4", "una"), dice("s4", "La", 5), dice("s4", "y", 2), dice("s4", "saqueo") + 0.05
    pon(lee("casete"), dice("s4", "llegó") - 0.2, -21, 0.2, dur=2.0, sale=0.5); pon(lee("enciende"), dice("s4", "mundo") - 0.4, -22); pon(salto(7), en - 0.15, -18); pon(linea(f - en), en, -31, sale=0.3)
    cambio(f - 0.15, -17); pon(bucle("selva", c - f + 0.7), f - 0.3, -17, entra=0.4, sale=0.8); pon(bucle("fogata", c - f + 0.4), f - 0.1, -19, -0.1, entra=0.2, sale=0.5); [pon(ritmo(lee("pala"), 0.9 + 0.05 * (k % 3)), f + 0.4 + 0.58 * k, -24, 0.1) for k in range(6)]; pon(lee("golpe"), f, -20, dur=3, sale=2)
    cambio(c - 0.2, -18); pon(bucle("campo", s - c + 0.5), c - 0.2, -25, entra=0.4, sale=0.6); pon(cepillo(9, 0.30, 7), c + 0.3, -20, -0.2); foto(c + 1.6, -19, 0.4); pon(lee("papel"), dice("s4", "vestigios"), -18, 0.3); pon(lee("vidrio"), s + 0.3, -22, -0.2); pon(lee("aliento"), sa - 1.4, -19); pon(lee("sub"), sa, -15); pon(ritmo(lee("olla"), 0.8), sa + 0.05, -26); pon(lee("cuenco_D3"), sa, -20, dur=3, sale=2)
    # 5: galería, mapa, fotografías y piezas
    g0, se, ar, co, cv = ini["s5"], dice("s5", "series"), dice("s5", "arqueológicas"), dice("s5", "cosmovisiones"), dice("s5", "conservación"); T0 = g0 + 0.55; D = (se + 0.1 - T0) / 5
    for i in range(1, 5): pon(lee("desliza"), T0 + D * i - 0.42, -17, 0.35 * (-1) ** i); pon(lee("aparece"), T0 + D * i, -19)
    cambio(se - 0.1, -18); [pon(lee(f"crotal_{('D6', 'F6', 'A6')[i % 3]}"), se + 0.2 + i * 0.27, -26, -0.6 + 0.2 * i, dur=1.4, sale=0.9) for i in range(7)]; [foto(ar + 0.05 + i * 0.12, -20 + (i == 0) * 3, -0.5 + 0.2 * i) for i in range(6)]
    cambio(co - 0.15, -18); pon(lee("cuenco_D3"), co - 0.1, -18, dur=5, sale=3); pon(lee("cuenco_A3"), co + 0.3, -23, dur=4, sale=3); pon(cepillo(8, 0.29, 11), cv - 0.1, -18, 0.2); foto(cv - 0.15, -18, -0.3)
    # 6: foro, claqueta y los lugares por los que preguntan
    a, au, ru, en, me, vi, tu, vs, nu = ini["s6"], dice("s6", "Arqueólogos"), dice("s6", "Rubio") + 0.25, dice("s6", "En", 2), dice("s6", "preguntas"), dice("s6", "proyecto"), dice("s6", "divulgarse"), dice("s6", "entretenimiento"), dice("s6", "nuevas")
    pon(lee("aliento"), au - 1.3, -19); pon(lee("aire_grave"), au - 0.2, -15); pon(bucle("cuarto", me - a), a, -21, entra=0.5, sale=0.6); pon(lee("interruptor"), au + 0.5, -20, 0.3, dur=1.5, sale=0.7); pon(lee("claqueta"), ru, -6); pon(lee("risa"), en + 0.7, -28, -0.2, entra=0.3, sale=1.2, dur=3); [pon(lee("toque"), dice("s6", w) - 0.05, -21, s) for w, s in (("niñas", -0.4), ("niños", 0.4), ("reporteros", 0))]; pon(lee("perilla"), dice("s6", "reporteros") + 0.3, -22, -0.3)
    cambio(me - 0.1, -17); r = np.random.default_rng(21); mur = sum(np.roll(ritmo(bucle("publico", 7), k), int(r.integers(0, 3 * SR)))[: int(4.6 * SR)] for k in (0.62, 0.74, 0.86)); pon(filtra(mur, [180, 1800], "band"), me - 0.2, -25, entra=0.5, sale=0.8, dur=vi - me + 0.6); [pon(ritmo(lee("olla"), 0.9 + 0.2 * r.random()), me + 0.3 + k * 0.7, -30, r.uniform(-0.6, 0.6)) for k in range(3)]; pon(bucle("bosque", tu - me), me, -27, entra=0.4, sale=0.6)
    cambio(vi - 0.15, -19); [pon(ritmo(lee("piedra"), 0.62), vi + 0.2 + k * 0.55, -27, 0.4) for k in range(4)]; pon(bucle("fogata", tu - vi), vi, -27, 0.3, sale=0.4); cambio(tu - 0.15, -17); pon(lee("sub"), tu - 0.1, -15); pon(lee("cuenco_D3"), tu, -19, dur=3.5, sale=2); [pon(lee("vidrio"), tu + 0.5 + k * 0.37, -27, -0.3 + 0.2 * k) for k in range(4)]
    foto(vs - 0.1, -15); pon(bucle("cuarto", fin["s6"] - vs), vs, -21, entra=0.3, sale=0.4); pon(lee("aliento"), nu - 1.6, -23); [pon(lee(f"crotal_{n}"), nu - 0.3 + k * 0.16, -25, -0.3 + 0.3 * k) for k, n in enumerate(("D6", "F6", "A6"))]
    # 7: constelación de pantallas, encuadre, recorrido y presente
    a, ta, k1, k2, fl, oc, so, tr = ini["s7"], dice("s7", "También"), dice("s7", "interpreta"), dice("s7", "transforma"), dice("s7", "contribuyendo"), dice("s7", "ocasiones"), dice("s7", "sociedades") - 0.4, dice("s7", "trabajo")
    pon(lee("sub"), a, -16); [pon(salto(30 + k), a + 0.5 + 0.55 * k, -25, 0.6 * (-1) ** k) for k in range(8)]; pon(linea(ta - a), a, -33, entra=0.5, sale=0.4)
    for q in (ta - 0.05, k1 - 0.15, k2 - 0.15): pon(lee("desliza"), q - 0.1, -17); foto(q + 0.38, -14)
    pon(salto(41), k1, -20); pon(salto(42), k2, -20); D = (oc - fl) / 5.6
    for i, n in enumerate(("cepillo", "pagina", "salto", "publico")): q = fl + D * i; pon(lee("aparece"), q, -17, -0.3 if i % 2 == 0 else 0.3); n == "cepillo" and pon(cepillo(3, 0.25, 15), q, -21, -0.3); n == "pagina" and pon(lee("pagina"), q, -16, 0.3); n == "salto" and pon(salto(43), q, -20, -0.3); n == "publico" and pon(lee("publico"), q, -29, 0.3, entra=0.2, sale=0.8, dur=1.8)
    pon(salto(44), oc - 0.5, -17); pon(estatica(0.5, 1, 45), so - 0.35, -21, entra=0.3, sale=0.15); pon(bucle("bosque", tr - so), so, -21, entra=0.3, sale=0.4); [foto(so + 0.05 + 0.16 * k, -19, -0.3 + 0.3 * k) for k in range(3)]; [foto(tr - 0.3 + 0.16 * k, -19, -0.3 + 0.3 * k) for k in range(3)]; pon(cepillo(5, 0.29, 16), tr, -21, 0.2)
    # 8: el aparato cambia; después la ciudad
    T = [dice("s8", "nuevas") - 0.75, dice("s8", "tecnologías") + 0.1, dice("s8", "labor") - 0.25, dice("s8", "mexicana") - 0.05]; po, pa, cm, z = dice("s8", "Porque"), dice("s8", "pasado") - 0.35, dice("s8", "comprender") + 0.35, fin["s8"]
    for k, t in enumerate(T): pon(lee("corte"), t, -15, -0.3 + 0.2 * k); pon(lee("aparece"), t + 0.62, -13); (pon(salto(50 + k), t + 0.4, -20) if k < 2 else pon(lee("enciende"), t + 0.3, -26, dur=1.2, sale=0.6))
    pon(lee("toque"), T[3] + 0.9, -16); pon(lee("desliza"), T[3] + 1.35, -21); cambio(po - 0.15, -16); pon(bucle("viento", pa - po + 1.4), po - 0.2, -22, entra=0.5, sale=1.0); pon(lee("aire_largo"), pa - 0.5, -14); pon(bucle("calle", z - pa + 0.2), pa + 0.4, -21, entra=1.0, sale=0.6); pon(lee("desliza"), cm - 0.05, -16); pon(lee("toque"), cm + 0.75, -20)
    # 9: la sala vacía; se apaga
    a, z = ini["s9"], fin["s9"]; off = z - 0.42; pon(bucle("cuarto", z - a + 0.3), a - 0.2, -19, entra=0.4, sale=0.3); pon(bucle("grillos", z - a), a, -31, 0.4, entra=0.5, sale=0.4); pon(linea(off - a), a, -29); [pon(salto(60 + k), dice("s9", w, n) + d, -22) for k, (w, n, d) in enumerate((("sabemos", 1, 0.15), ("lo", 2, -0.12)))]
    pon(lee("perilla"), off - 0.05, -7); pon(lee("apaga"), off, -16); pon(lee("golpe"), z + 0.3, -12, dur=5, sale=3); pon(lee("bombo"), z + 0.3, -7); pon(lee("cuenco_D3"), z + 0.35, -17); [pon(lee(f"crotal_{n}"), z + 1.2 + k * 0.16, -24, -0.3 + 0.3 * k) for k, n in enumerate(("D6", "F6", "A6"))]


# nivel de la música en cada sección, en LUFS y sin contar la atenuación bajo la voz
NIVEL = dict(s1=-20.5, s2=-18.0, s3=-18.5, s4=-18.5, s5=-18.5, s6=-18.5, s7=-20.0, s8=-17.5, s9=-22.5, cierre=-19.0)
PISTAS = dict(orquesta=1.0, metales=-2.0, teclas=0.0, bajo=-3.0, bateria=-5.0, antiguos=-5.0, sintes=-6.0)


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
    mu = gra * (1 - act * (1 - db(-6.0))) + med_ * (1 - act * (1 - db(-10.5))) + agu * (1 - act * (1 - db(-7.5))); ef = e.x * (1 - act * (1 - db(-3))) * db(4)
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
