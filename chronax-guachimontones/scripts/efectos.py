"""Efectos sintetizados, sincronizados con el plan: viento, campo, pasos en grava, golpe de madera y aire de las transiciones."""
import numpy as np, soundfile as sf
from sintesis import *
from plan import R, FIN, a_reel

n = int(round(FIN * SR)); r = np.random.default_rng(77); S = {k: np.zeros((n, 2)) for k in ("viento", "campo", "pasos", "madera", "aire", "marcas")}; t = np.arange(n) / SR
def env(p): p = np.array([(a_reel(a), b) for a, b in p], float); return np.interp(t, p[:, 0], p[:, 1])[:, None]
# El ambiente calla de 78.4 a 84.4, mientras se ve el punto de apoyo
SIL = [(78.3, 0), (84.5, 0)]
V = np.stack([banda(rosa(n, r), 110, 900) * (.30 + .9 * lenta(n, r, .25)) for _ in (0, 1)], 1) * .10
S["viento"] += V * env([(0, .9), (.5, 1.3), (1.6, 1.2), (3.4, .5), (6.8, .4), (7.6, .5), (12.6, .6), (17.5, .7), (20.5, .9), (25, 1.3), (28, .8), (42, .5), (46, .6), (50, 1.1), (53, .9), (58.9, .5), (60, .10), (77.0, .10), *SIL, (86.7, .15), (88, .7), (91, .8), (96.3, .7), (97.6, .9), (200, .9)])
raf = t_(2.6); u = raf / 2.6; x = np.stack([banda(rosa(len(raf), r), 180, 1700) for _ in (0, 1)], 1) * (np.sin(np.pi * u) ** 1.5 * .085)[:, None]; suma(S["viento"], x, 0.02); suma(S["viento"], x[:, ::-1] * .7, a_reel(96.1))           # ráfaga de apertura, repetida en el cierre para el bucle
hoj = np.stack([filtro(banda(r.normal(size=n), 1800, 8500), 6500) * lenta(n, r, .8) ** 2.2 for _ in (0, 1)], 1) * .05; gr = np.zeros(n)
for f, k, ph in ((4350, 31, 0), (4720, 27, 2.1)): gr += np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * k * t + ph), 0, 1) ** 2 * np.clip(np.sin(2 * np.pi * (.9 + .13 * ph) * t + ph) * 3, 0, 1) * .005
S["campo"] += (hoj + np.stack([gr, np.roll(gr, 900)], 1)) * env([(0, 0), (1.15, 0), (1.5, .6), (3.4, .2), (7, 0), (12.5, 0), (13.3, .9), (19.5, .9), (22, .7), (25, .3), (45, .25), (46, .7), (52, .7), (58.6, .5), (59.3, 0), (77, 0), *SIL, (86.7, 0), (87.5, .8), (91, .9), (96.2, .8), (97, .3), (200, .2)])


def pisada(v=1.0):
    """Paso en grava: dos apoyos (talón y punta) hechos de muchos granos cortos."""
    y = np.zeros(int(.42 * SR))
    for t0, k, g in ((.0, 46, 1.0), (.13, 34, .7)):
        for _ in range(k): d = t_(r.uniform(.004, .014)); q = np.sin(2 * np.pi * r.uniform(1300, 5200) * d) * np.exp(-d * r.uniform(260, 700)) + r.normal(size=len(d)) * np.exp(-d * 520) * .5; i = int((t0 + abs(r.normal(0, .035))) * SR); y[i:i + len(q)] += (q * r.pareto(3.2) * g * .5)[:len(y) - i]
        d = t_(.09); i = int(t0 * SR); y[i:i + len(d)] += np.sin(2 * np.pi * 88 * d) * np.exp(-d * 48) * .5 * g
    return np.tanh(y) * v


for k, x in enumerate(np.arange(90.95, 94.25, .527)): suma(S["pasos"], pan(pisada(.40 * r.uniform(.85, 1.1)), (-1) ** k * .22), a_reel(x) + r.normal(0, .012))
for k, x in enumerate(np.arange(45.8, 47.1, .50)): suma(S["pasos"], pan(pisada(.22), (-1) ** k * .22), a_reel(x))
# golpe de madera al aparecer la silueta del poste; otro, apagado, sobre el eje de la comparación
def madera(v, f=196, seco=1.0): d = t_(.9); return (sum(np.sin(2 * np.pi * f * q * d + p) * np.exp(-d * z) * a for q, z, a, p in ((1, 11, 1, 0), (2.42, 17, .55, .4), (4.1, 28, .35, 1), (6.3, 46, .2, 2))) + banda(r.normal(size=len(d)), 300, 2600) * np.exp(-d * 90) * .8 * seco) * np.clip(d / .0012, 0, 1) * v
suma(S["madera"], pan(madera(.55), 0), a_reel(55.05)); suma(S["madera"], pan(madera(.16, 230, .5), 0), a_reel(74.6)); S["madera"] += reverb(S["madera"], 1.3, .3, .01, 6) * .30
def toque(f, v, q=26): d = t_(.35); return (np.sin(2 * np.pi * f * d) * np.exp(-d * q) + .3 * np.sin(2 * np.pi * f * 2.76 * d) * np.exp(-d * q * 2)) * np.clip(d / .002, 0, 1) * v
for k in range(10): suma(S["marcas"], pan(toque(420 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19, 21][k] / 12) * .8, .055), np.sin(k / 10 * 2 * np.pi) * .5), a_reel(23.85 + .30 * k))
for k, x in enumerate((39.25, 39.60, 39.95)): suma(S["marcas"], pan(toque(392 * (1, 1.25, 1.5)[k], .10, 16), (-.4, 0, .4)[k]), a_reel(x))
for k in range(13): suma(S["marcas"], pan(toque(150 + 9 * k, .07, 34), (-1) ** k * .2), a_reel(47.50 + k * .105))
for k in range(4): suma(S["marcas"], pan(toque(276 + 14 * k, .08, 34), (-1) ** k * .2), a_reel(49.95 + k * .19))
S["marcas"] += reverb(S["marcas"], 1.2, .4, .01, 8) * .35
def aire(d, v, f=(260, 1900)): x = t_(d); return pan(banda(rosa(len(x), r), *f) * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2.4 * v, 0)
for t0, d, v in ((.85, .8, .06), (6.5, 1.1, .05), (9.0, 1.0, .05), (12.3, 1.0, .05), (19.3, 1.5, .05), (22.2, 3.6, .05), (41.6, 1.0, .05), (45.1, 1.0, .05), (52.3, 1.2, .05), (58.5, 1.1, .05), (62.6, .9, .035), (65.7, .9, .035), (68.5, .9, .035), (73.0, 1.0, .04), (86.3, 1.0, .05), (90.3, 1.0, .05), (95.9, 1.0, .05)): suma(S["aire"], aire(d, v), a_reel(t0))
for k, v in S.items(): print(f"{k:8s} pico {20*np.log10(np.abs(v).max()+1e-9):6.1f} dB   rms {20*np.log10(np.sqrt((v**2).mean())+1e-9):6.1f} dB")
m = filtro(sum(S.values()), 30, "high"); sf.write(R / "audio" / "pistas" / "efectos.wav", m, SR, subtype="PCM_24" if np.abs(m).max() < 1 else "FLOAT"); print("pico", np.abs(m).max())
