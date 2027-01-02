"""Efectos sonoros sintetizados y sincronizados con el plan de montaje."""
from pathlib import Path
import numpy as np, soundfile as sf
from sintesis import *
from plan import TOMAS, FIN

R = Path(__file__).resolve().parent.parent; n = int(FIN * SR); r = np.random.default_rng(77); S = {k: np.zeros((n, 2)) for k in ("lluvia", "viento", "monte", "agua", "cisterna", "piedra", "paso")}
A, B, C, F = (TOMAS[f"chultun_{k}"]["ini"] for k in "abcf")


def envolvente(puntos): t = np.arange(n) / SR; p = np.array(puntos, float); return np.interp(t, p[:, 0], p[:, 1])


def gota(f=900, v=1.0, d=.22, sube=.5):
    """Burbuja de Minnaert: seno amortiguado cuyo tono sube al cerrarse la cavidad."""
    t = t_(d); ff = f * (1 + sube * (1 - np.exp(-t * 28))); return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * (18 + f / 90)) * np.clip(t / .0012, 0, 1) * v


def lluvia(dens, seg, brillo=1.0):
    """Lluvia: fondo de ruido filtrado más impactos sueltos de gota."""
    m = int(seg * SR); y = np.stack([banda(rosa(m, r), 500, 9000 * brillo) for _ in (0, 1)], 1) * .5 + np.stack([banda(r.normal(size=m), 2500, 11000 * brillo) for _ in (0, 1)], 1) * .16
    for _ in range(int(dens * seg)): k = r.integers(0, max(1, m - 2000)); f = r.uniform(1500, 6500) * brillo; t = t_(.018); g = np.sin(2 * np.pi * f * t) * np.exp(-t * r.uniform(220, 500)) * r.pareto(3) * .9; y[k:k + len(g)] += pan(g, r.uniform(-.9, .9))[:m - k]
    return np.clip(y, -3, 3)


# lluvia: abre con el mascarón, vuelve en el chultún (ahogada al bajar) y con Chaac
L = lluvia(260, FIN) * .16; sorda = filtro(L, 900)
e = envolvente([(0, .55), (3.0, .6), (6.3, .35), (7.2, 0), (A, 0), (A + 1.2, .8), (A + 5.2, .9), (A + 7.2, .35), (B, .30), (B + .8, 0), (C - .1, 0), (C + .6, .25), (C + 4.2, .22), (C + 5.6, 0), (91.2, 0), (92.6, .75), (96.5, .8), (F + .6, .55), (100.9, .30), (103.2, .10), (FIN, 0)]); so = envolvente([(0, 0), (A + 5.4, 0), (A + 7.2, .7), (B + .8, .7), (C, .8), (C + 5.8, .9), (C + 6, 0), (F, 0), (F + .6, .6), (101, .3), (102, 0), (FIN, 0)])
S["lluvia"] += L * (e * (1 - so))[:, None] + sorda * (e * so)[:, None] * 1.6
# viento y vegetación en exteriores
V = np.stack([banda(rosa(n, r), 110, 900) * (.25 + .9 * lenta(n, r, .22)) for _ in (0, 1)], 1) * .09
S["viento"] += V * envolvente([(0, .3), (6.4, .5), (8, .9), (13, .9), (19, .6), (20, .2), (42.3, .1), (43.5, .8), (51, .8), (52, 1.1), (66, 1.1), (68, 1.0), (74, .8), (77.5, .5), (84.5, .5), (87, .9), (92, .6), (97.5, .3), (101, .8), (FIN, .5)])[:, None]
H = np.stack([filtro(banda(r.normal(size=n), 1800, 8500), 6500) * lenta(n, r, .8) ** 2.2 for _ in (0, 1)], 1) * .055; t = np.arange(n) / SR; grillo = np.zeros(n)
for f, k, ph in ((4350, 31, 0), (4720, 27, 2.1), (3980, 35, 4)): grillo += np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * k * t + ph), 0, 1) ** 2 * np.clip(np.sin(2 * np.pi * (.9 + .13 * ph) * t + ph) * 3, 0, 1) * .006
S["monte"] += (H + np.stack([grillo, np.roll(grillo, 900)], 1)) * envolvente([(0, 0), (12.6, 0), (13.4, .9), (19, .8), (19.8, .2), (22, 0), (42.4, 0), (43.4, 1.0), (51.5, 1.0), (53, .5), (60, .5), (61, 0), (86.6, 0), (87.3, .5), (91, .3), (92, 0), (100.9, 0), (102, .6), (FIN, .3)])[:, None]
# gota protagonista: cae, golpea la caliza a los 0,55 s de la toma y escurre
g0 = TOMAS["gota"]["ini"]; sil = t_(.5); suma(S["paso"], pan(banda(r.normal(size=len(sil)), 1200, 5200) * (sil / .5) ** 3 * .05, 0), g0 + .05); golpe = np.zeros((int(1.2 * SR), 2))
suma(golpe, pan(gota(620, .9, .35, .55), 0), 0); suma(golpe, pan(filtro(r.normal(size=int(.03 * SR)), 5200) * np.exp(-t_(.03) * 190) * .5, 0), 0)
for k in range(9): suma(golpe, pan(gota(r.uniform(1500, 3400), r.uniform(.05, .16), .12), r.uniform(-.8, .8)), .06 + r.uniform(0, .38))
suma(S["agua"], golpe * 1.25, g0 + .545); es = t_(2.6); suma(S["agua"], pan(banda(r.normal(size=len(es)), 900, 3600) * np.sin(np.pi * np.clip(es / 2.6, 0, 1)) ** 1.2 * .012, .1), g0 + .9)
for k in range(7): suma(S["agua"], pan(gota(r.uniform(900, 2100), r.uniform(.03, .07), .14), r.uniform(-.3, .3)), g0 + 1.1 + k * .27 + r.uniform(0, .12))


def chorro(d, f0, f1, v):
    """Agua que cae dentro de la cisterna: burbujas y ruido; la resonancia de la cavidad sube de tono al llenarse."""
    m = int(d * SR); y = np.zeros((m, 2)); u = np.linspace(0, 1, m); x = banda(rosa(m, r), 180, 5200); out = np.zeros(m); b = 2048; zi = None
    for a in range(0, m, b):                              # filtro resonante que se desplaza
        f = f0 * (f1 / f0) ** u[a]; s = butter(1, (f * .86, f * 1.16), "band", fs=SR, output="sos"); zi = np.zeros((s.shape[0], 2)) if zi is None else zi; out[a:a + b], zi = sosfilt(s, x[a:a + b], zi=zi)
    y += pan(out * 1.1 + x * .22, 0)
    for _ in range(int(d * 42)): k = r.uniform(0, d - .2); suma(y, pan(gota(r.uniform(350, 1500) * (1 + .4 * k / d), r.pareto(2.6) * .09, .16), r.uniform(-.6, .6)), k)
    return y * v


esc = banda(rosa(n, r), 700, 4200); S["agua"] += np.stack([esc, np.roll(esc, 400)], 1) * .050 * envolvente([(A + .8, 0), (A + 2.5, .8), (A + 5, 1), (A + 7, .25), (B + .5, 0), (FIN, 0)])[:, None]
cae = chorro(B - A - 3.0, 210, 250, .12); suma(S["cisterna"], cae * np.clip(np.linspace(0, 6, len(cae)), .12, 1)[:, None], A + 3.4)
lle = chorro(4.6, 190, 420, .16); u = np.linspace(0, 4.6, len(lle)); suma(S["cisterna"], lle * (np.clip(u / .3, 0, 1) * np.clip((4.6 - u) / .7, 0, 1))[:, None], C - .05)
hun = t_(2.2); suma(S["cisterna"], pan(filtro(rosa(len(hun), r), 260) * np.sin(np.pi * hun / 2.2) ** 2 * .11, 0), C + 4.0)
for k in range(22): suma(S["cisterna"], pan(gota(r.uniform(240, 620), r.uniform(.05, .13), .22, .9), r.uniform(-.6, .6)), C + 4.5 + r.uniform(0, 1.3))
for k, (dt, f) in enumerate(((.45, 720), (1.15, 980), (1.75, 640), (2.35, 860), (2.9, 560))): suma(S["cisterna"], pan(gota(f, .34, .35, .5), (-1) ** k * .3), F + dt)
suma(S["cisterna"], pan(gota(540, .55, .5, .5), 0), 102.35)                 # gota final sobre el sello
# talla de la cisterna y bruñido del estuco
for k in range(9): d = t_(.16); x = (sum(np.sin(2 * np.pi * f * r.uniform(.96, 1.04) * d) * np.exp(-d * q) for f, q in ((1900, 60), (3150, 85), (4700, 120))) * .22 + banda(r.normal(size=len(d)), 900, 7000) * np.exp(-d * 75) * .5) * r.uniform(.6, 1); suma(S["piedra"], pan(x * .30, r.uniform(-.4, .4)), B + .62 + k * .235 + r.normal(0, .02))
for k in range(4): d = t_(.5); suma(S["piedra"], pan(banda(r.normal(size=len(d)), 700, 3800) * np.sin(np.pi * d / .5) ** 1.6 * .035, (-1) ** k * .35), B + 2.8 + k * .46)
# etapas de la pirámide: golpe grave de piedra al asentar cada cuerpo
P = TOMAS["adivino_b"]
def asienta(v=1.0, f=78): d = t_(.7); return np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-d * 30))) / SR) * np.exp(-d * 8) * v * .5 + filtro(r.normal(size=len(d)), 900) * np.exp(-d * 22) * v * .22
for k, x in enumerate((.10, .75, 1.35, 1.95, 2.55)): suma(S["piedra"], pan(asienta(.55, 88 - 4 * k), 0), P["ini"] + (x + .42) / P["vel"])
# greca: las piezas se apartan y vuelven a encajar
M = TOMAS["monjas_b"]["ini"]; d = t_(1.1); suma(S["piedra"], pan(banda(r.normal(size=len(d)), 300, 2600) * np.sin(np.pi * d / 1.1) ** 1.3 * .05, 0), M + .3)
def encaja(v): d = t_(.10); return ((np.sin(2 * np.pi * r.uniform(520, 980) * d) + .5 * np.sin(2 * np.pi * r.uniform(1500, 2400) * d)) * np.exp(-d * 62) * .4 + filtro(r.normal(size=len(d)), 3800) * np.exp(-d * 120) * .5) * v
for t0, dt, m, v in ((1.55, .052, 24, .22), (3.0, .05, 20, .11), (3.5, .06, 22, .10)):
    for k in range(m): suma(S["piedra"], pan(encaja(v * r.uniform(.6, 1)), r.uniform(-.5, .5)), M + t0 + .62 + k * dt + r.normal(0, .006))
# trueno lejano y transiciones de aire
d = t_(4.5); suma(S["lluvia"], pan(filtro(rosa(len(d), r), 130) * np.clip(d / .35, 0, 1) * np.exp(-d * .95) * (.6 + .6 * lenta(len(d), r, 3)) * .42, -.3), 92.25)
def aire(d, v, f=(260, 1900)): x = t_(d); return pan(banda(rosa(len(x), r), *f) * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2.4 * v, 0)
for t0, d, v in ((6.2, 1.2, .07), (8.3, 1.3, .08), (12.3, 1.0, .045), (18.7, 1.0, .05), (A + 4.9, 1.9, .09), (41.9, 1.1, .05), (59.9, 1.1, .05), (61.2, 1.9, .06), (67.0, 1.1, .05), (68.9, 2.2, .05), (77.1, .9, .05), (97.1, 1.0, .06), (100.3, 1.2, .05)): suma(S["paso"], aire(d, v), t0)
S["cisterna"] = S["cisterna"] * .75 + reverb(S["cisterna"], 4.2, .15, .012, 5, 1.3) * .9; S["piedra"] = S["piedra"] + reverb(S["piedra"], 1.5, .3, .01, 6) * .30; S["agua"] = S["agua"] + reverb(S["agua"], 1.8, .5, .012, 8) * .35
for k, v in S.items(): print(f"{k:9s} pico {20*np.log10(np.abs(v).max()+1e-9):6.1f} dB   rms {20*np.log10(np.sqrt((v**2).mean())+1e-9):6.1f} dB")
m = sum(S.values()); m = filtro(m, 30, "high"); sf.write(R / "audio" / "pistas" / "efectos.wav", m, SR, subtype="PCM_24" if np.abs(m).max() < 1 else "FLOAT"); print("pico", np.abs(m).max())
