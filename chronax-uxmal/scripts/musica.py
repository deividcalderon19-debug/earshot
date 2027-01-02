"""Música original del reel. Ambiente cinematográfico en re menor: colchón de cuerdas, láminas pulsadas, flauta suave y percusión de parche.

No pretende reconstruir música maya prehispánica. Los compases se ajustan a los cortes de escena para que armonía e imagen cambien juntas.
"""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from sintesis import *

R = Path(__file__).resolve().parent.parent; FIN = 105.0; r = np.random.default_rng(2026); n = int(FIN * SR)
cuerda, lamina, parche, flauta, bajo = (np.zeros((n, 2)) for _ in range(5))


def colchon(m, d, corte=1500, ataque=1.3, suelta=1.8, v=1.0):
    t = t_(d + suelta); f = hz(m); y = np.zeros((len(t), 2)); e = np.clip(t / ataque, 0, 1); e = e * e * (3 - 2 * e) * np.where(t < d, 1, np.exp(-(t - d) / (suelta * .32)))
    for k in range(5):
        df = f * 2 ** ((k - 2) * 5.5 / 1200 + r.normal(0, 1.2) / 1200); vib = 1 + .0022 * np.sin(2 * np.pi * (4.6 + .25 * k) * t + r.uniform(0, 6)) * np.clip(t / 2 - .3, 0, 1); ph = 2 * np.pi * np.cumsum(df * vib) / SR + r.uniform(0, 6); x = np.zeros(len(t))
        for h in range(1, 15):
            if df * h > 7000: break
            x += np.sin(ph * h + r.uniform(0, 6)) / h / np.sqrt(1 + (df * h / corte) ** 4)
        y += pan(x, (k - 2) * .38)
    return y * e[:, None] * v * .12


def pulsada(m, v=1.0, d=2.6):
    """Lámina de timbre cálido: modos 1, 3.93 y 9.5 con golpe de baqueta."""
    t = t_(d); f = hz(m); x = np.sin(2 * np.pi * f * t) * np.exp(-t * (2.1 + f / 700)) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * (7 + f / 200)) + .08 * np.sin(2 * np.pi * f * 9.5 * t) * np.exp(-t * 24) + .25 * np.sin(4 * np.pi * f * t) * np.exp(-t * 4)
    g = filtro(r.normal(size=len(t)), 1800) * np.exp(-t * 160) * .10; return (x + g) * np.clip(t / .0025, 0, 1) * v * .30


def tambor(f=72, v=1.0, d=1.5, seco=.35):
    """Parche grave: caída de tono y modos de membrana circular."""
    t = t_(d); ff = f * (1 + .42 * np.exp(-t * 26)); ph = 2 * np.pi * np.cumsum(ff) / SR
    x = np.sin(ph) * np.exp(-t * 4.2) + .42 * np.sin(ph * 1.594 + .4) * np.exp(-t * 9) + .25 * np.sin(ph * 2.136 + 1) * np.exp(-t * 13) + .14 * np.sin(ph * 2.653) * np.exp(-t * 18)
    return (x + banda(r.normal(size=len(t)), 250, 2400) * np.exp(-t * 70) * seco) * np.clip(t / .0015, 0, 1) * v * .5


def sonaja(v=1.0): t = t_(.16); return banda(r.normal(size=len(t)), 4200, 9800) * np.clip(t / .018, 0, 1) * np.exp(-t * 34) * v * .10


def soplo(notas, v=1.0):
    """Flauta: nota con ligadura, vibrato tardío y aire. notas = [(inicio, duración, midi)]."""
    d = notas[-1][0] + notas[-1][1] + .8; t = t_(d); f = np.zeros(len(t)); a = np.zeros(len(t)); vb = np.zeros(len(t))
    for i, (t0, du, m) in enumerate(notas):
        k = (t >= t0) & (t < (notas[i + 1][0] if i + 1 < len(notas) else d)); f[k] = m; q = (t >= t0) & (t < t0 + du); a[q] = np.clip((t[q] - t0) / .11, 0, 1) * np.clip((t0 + du - t[q]) / .22, 0, 1) * (1 - .25 * np.clip((t[q] - t0) / du, 0, 1)); vb[q] = np.clip((t[q] - t0 - .35) / .6, 0, 1)
    f[f == 0] = notas[0][2]; f = filtro(f - f[0], 9, orden=1) + f[0]; f = hz(f + .16 * vb * np.sin(2 * np.pi * 4.9 * t)); a = filtro(a, 14, orden=1); ph = 2 * np.pi * np.cumsum(f) / SR; aire = banda(r.normal(size=len(t)), 900, 5200) * .035
    return ((np.sin(ph) + .20 * np.sin(2 * ph + .3) + .10 * np.sin(3 * ph) + .03 * np.sin(4 * ph)) * (1 + .03 * lenta(len(t), r, 6)) + aire) * a * v * .22


# compases: cada escena contiene un número entero de compases de ~3,2 s
ESC = [(0, 6.6, 2), (6.6, 19.1, 4), (19.1, 42.6, 7), (42.6, 51.9, 3), (51.9, 67.4, 5), (67.4, 86.7, 6), (86.7, 100.6, 4), (100.6, 105.0, 1)]
C = [(a + (b - a) * i / k, (b - a) / k, e) for e, (a, b, k) in enumerate(ESC) for i in range(k)]
# acordes (notas MIDI) por compás: bajo + voces
Dm, Bb, F, Cc, Gm, Am, Dsus, D5 = [38, 57, 62, 65, 69], [34, 58, 62, 65, 69], [41, 57, 60, 65, 69], [36, 55, 60, 64, 67], [43, 58, 62, 67, 70], [45, 57, 60, 64, 69], [38, 57, 62, 67, 69], [38, 57, 62, 64, 69]
PROG = [Dm, Dsus,  Dm, Bb, F, Cc,  Dm, Dm, Bb, Gm, F, Cc, Dsus,  Bb, F, Dm,  Dm, F, Cc, Gm, Dm,  Dm, Bb, F, Cc, Gm, Am,  Dm, Bb, Gm, Dsus,  D5]
NIV = {0: .55, 1: .8, 2: .62, 3: .75, 4: .95, 5: .95, 6: .78, 7: 1.0}; assert len(PROG) == len(C)
for i, ((t0, d, e), A) in enumerate(zip(C, PROG)):
    v = NIV[e]
    for k, m in enumerate(A[1:]): suma(cuerda, colchon(m, d, 900 + 900 * v, v=v * (.8 if k else .9)), t0 - .25)
    if e in (1, 4, 5, 7): suma(cuerda, colchon(A[0] + 12, d, 700, v=v * .9), t0 - .2)
    tt = t_(d + .6); f = hz(A[0]); suma(bajo, pan((np.sin(2 * np.pi * f * tt) + .35 * np.sin(4 * np.pi * f * tt)) * np.clip(tt / .25, 0, 1) * np.clip((d + .6 - tt) / .7, 0, 1) * .16 * v, 0), t0 - .1)
    q = d / 8                                                             # corcheas
    P = [A[1] + 12, A[2] + 12, A[3] + 12, A[4] + 12]
    if e == 0: pat = {2: 3, 5: 1, 7: 2}
    elif e == 1: pat = {0: 0, 3: 2, 4: 3, 6: 1}
    elif e == 2: pat = {0: 0, 1: 2, 2: 3, 3: 1, 4: 2, 5: 3, 6: 1, 7: 2}        # ostinato de gotas
    elif e == 3: pat = {0: 1, 3: 3, 6: 2}
    elif e == 4: pat = {0: 0, 2: 2, 3: 3, 5: 1, 6: 2}
    elif e == 5: pat = {0: 0, 1: 1, 3: 2, 4: 3, 6: 2, 7: 1}
    elif e == 6: pat = {0: 3, 4: 2} if i % 2 else {0: 2, 3: 3, 6: 1}
    else: pat = {0: 0, 1: 1, 2: 2, 3: 3}
    for b, k in pat.items(): suma(lamina, pan(pulsada(P[k] + (12 if r.random() < .12 and e in (2, 5) else 0), v=r.uniform(.55, .85) * (.8 if e == 2 else 1)), r.uniform(-.55, .55)), t0 + b * q + r.normal(0, .007))
    G = {1: [(0, .8), (4.5, .35)], 2: [(0, .45)], 4: [(0, 1.0), (3, .35), (4, .6), (7, .3)], 5: [(0, .9), (3, .4), (4.5, .5), (6, .35)], 6: [(0, .55)]}.get(e, [])
    for b, g in G: suma(parche, pan(tambor(70 if b == 0 else 92, g, seco=.3), -.12 if b == 0 else .2), t0 + b * q + r.normal(0, .005))
    if e in (4, 5):
        for b in (1, 2, 5, 6, 7): suma(parche, pan(sonaja(r.uniform(.35, .8)), .45), t0 + b * q + r.normal(0, .006))
suma(parche, pan(tambor(62, 1.0, 2.2, .25), 0), 100.6); suma(parche, pan(tambor(62, .55, 2.2, .2), 0), .0)
# melodía de flauta en los momentos sin voz o de voz espaciada
for t0, v, N_ in ((11.9, .6, [(0, .9, 74), (.95, .55, 72), (1.55, 1.7, 69)]), (47.6, .62, [(0, .8, 77), (.85, .5, 76), (1.4, 1.8, 74)]), (59.9, .5, [(0, .5, 69), (.55, .5, 72), (1.1, 1.5, 74)]), (85.7, .6, [(0, .65, 76), (.7, .55, 72), (1.3, 1.7, 74)]), (100.7, .8, [(0, .9, 69), (.95, .7, 76), (1.7, 2.3, 74)])): suma(flauta, pan(soplo(N_, v), .15), t0)
seco = cuerda * .95 + lamina * .80 + parche * .85 + flauta * .75 + bajo * .9; envio = cuerda * .45 + lamina * .75 + parche * .30 + flauta * 1.0
m = seco + reverb(envio, 3.6) * .55; t = np.arange(n) / SR; m *= (np.clip(t / .5, 0, 1) * np.clip((FIN - t) / 1.6, 0, 1) ** 1.3)[:, None]; m = filtro(m, 32, "high"); m = filtro(m, 13500)
m /= np.abs(m).max() / .7; sf.write(R / "audio" / "pistas" / "musica.wav", m, SR, subtype="PCM_24"); print("música", m.shape, "rms", 20 * np.log10(np.sqrt((m ** 2).mean())))
