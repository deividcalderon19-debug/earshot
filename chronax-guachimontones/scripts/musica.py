"""Música original del reel, sintetizada aquí: colchón de cuerdas, láminas pulsadas, flauta suave y parche grave.

Es un fondo contemporáneo; no pretende reconstruir música prehispánica. Baja a una sola nota sostenida durante la revelación del punto de apoyo.
"""
import numpy as np, soundfile as sf
from sintesis import *
from plan import R, FIN, FIN_REF, REF, a_reel

r = np.random.default_rng(2027); n = int(round(FIN * SR)); cuerda, lamina, parche, flauta, bajo = (np.zeros((n, 2)) for _ in range(5))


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


def tambor(f=72, v=1.0, d=1.5, seco=.3):
    """Parche grave: caída de tono y modos de membrana circular."""
    t = t_(d); ff = f * (1 + .42 * np.exp(-t * 26)); ph = 2 * np.pi * np.cumsum(ff) / SR; x = np.sin(ph) * np.exp(-t * 4.2) + .42 * np.sin(ph * 1.594 + .4) * np.exp(-t * 9) + .25 * np.sin(ph * 2.136 + 1) * np.exp(-t * 13)
    return (x + banda(r.normal(size=len(t)), 250, 2400) * np.exp(-t * 70) * seco) * np.clip(t / .0015, 0, 1) * v * .5


def soplo(notas, v=1.0):
    """Flauta: notas ligadas, vibrato tardío y aire. notas = [(inicio, duración, midi)]."""
    d = notas[-1][0] + notas[-1][1] + .8; t = t_(d); f = np.zeros(len(t)); a = np.zeros(len(t)); vb = np.zeros(len(t))
    for i, (t0, du, m) in enumerate(notas): k = (t >= t0) & (t < (notas[i + 1][0] if i + 1 < len(notas) else d)); f[k] = m; q = (t >= t0) & (t < t0 + du); a[q] = np.clip((t[q] - t0) / .11, 0, 1) * np.clip((t0 + du - t[q]) / .22, 0, 1) * (1 - .25 * np.clip((t[q] - t0) / du, 0, 1)); vb[q] = np.clip((t[q] - t0 - .35) / .6, 0, 1)
    f[f == 0] = notas[0][2]; f = filtro(f - f[0], 9, orden=1) + f[0]; f = hz(f + .16 * vb * np.sin(2 * np.pi * 4.9 * t)); a = filtro(a, 14, orden=1); ph = 2 * np.pi * np.cumsum(f) / SR
    return ((np.sin(ph) + .20 * np.sin(2 * ph + .3) + .10 * np.sin(3 * ph)) * (1 + .03 * lenta(len(t), r, 6)) + banda(r.normal(size=len(t)), 900, 5200) * .035) * a * v * .22


# compases por escena (la 7 se parte en la comparación, la revelación y la salida)
L = [e["ini"] for e in REF["escenas"]] + [FIN_REF]; cortes = [L[0], L[1], L[2], L[3], L[4], L[5], L[6], 78.3, 84.0, L[7], FIN_REF]; por = [2, 3, 4, 4, 4, 4, 2, 1, 1, 4]; cortes = [a_reel(x) for x in cortes]
C = [(a + (b - a) * i / k, (b - a) / k, e) for e, (a, b, k) in enumerate(zip(cortes, cortes[1:], por)) for i in range(k)]
Am, F, G_, Em, C_, Dm, Asus, E5 = [45, 57, 60, 64, 69], [41, 57, 60, 65, 69], [43, 55, 59, 62, 67], [40, 55, 59, 64, 67], [48, 55, 60, 64, 67], [38, 57, 62, 65, 69], [45, 57, 62, 64, 69], [40, 52, 59, 64, 71]
PROG = [Asus, Am, F, C_, G_, Am, F, C_, G_, Dm, F, Am, G_, Am, Em, F, E5, Dm, Am, F, G_, Dm, Am, E5, Am, F, C_, G_, Asus]; NIV = [.5, .8, .75, .85, .8, .7, .65, 0, .5, .8]; assert len(PROG) == len(C)
PAT = {0: {3: 3, 6: 1}, 1: {0: 0, 3: 2, 4: 3, 6: 1}, 2: {0: 0, 2: 2, 3: 3, 5: 1, 6: 2}, 3: {0: 0, 2: 2, 3: 3, 5: 1, 6: 2, 7: 3}, 4: {0: 0, 1: 1, 2: 2, 3: 3, 4: 2, 6: 3}, 5: {0: 1, 3: 3, 6: 2}, 6: {0: 0, 4: 2}, 7: {}, 8: {0: 2, 5: 3}, 9: {0: 0, 3: 2, 4: 3, 6: 1}}
for i, ((t0, d, e), A) in enumerate(zip(C, PROG)):
    v = NIV[e]; q = d / 8
    if e == 7: suma(cuerda, colchon(69, d, 900, 1.2, 1.5, .42), t0); suma(cuerda, colchon(57, d, 600, 1.2, 1.5, .35), t0); continue
    for k, m in enumerate(A[1:]): suma(cuerda, colchon(m, d, 850 + 900 * v, v=v * (.8 if k else .9)), t0 - .25)
    tt = t_(d + .6); f = hz(A[0]); suma(bajo, pan((np.sin(2 * np.pi * f * tt) + .35 * np.sin(4 * np.pi * f * tt)) * np.clip(tt / .25, 0, 1) * np.clip((d + .6 - tt) / .7, 0, 1) * .15 * v, 0), t0 - .1); P = [x + 12 for x in A[1:]]
    for b, k in PAT[e].items(): suma(lamina, pan(pulsada(P[k] + (12 if r.random() < .15 and e in (3, 4) else 0), v=r.uniform(.5, .8)), r.uniform(-.5, .5)), t0 + b * q + r.normal(0, .007))
    for b, g in {1: [(0, .6)], 3: [(0, .7), (4.5, .3)], 4: [(0, .6), (3, .25)], 9: [(0, .5)]}.get(e, []): suma(parche, pan(tambor(70 if b == 0 else 92, g), -.12 if b == 0 else .2), t0 + b * q)
suma(parche, pan(tambor(60, .7, 2.2, .2), 0), a_reel(1.20)); suma(parche, pan(tambor(60, .6, 2.2, .2), 0), a_reel(30.5))
for t0, v, N_ in ((3.0, .30, [(0, .6, 76), (.65, 1.5, 74)]), (17.2, .5, [(0, .5, 72), (.55, 1.3, 76)]), (26.3, .55, [(0, .5, 76), (.55, .45, 79), (1.05, .9, 76)]), (42.9, .55, [(0, .6, 72), (.65, .5, 74), (1.2, 1.2, 76)]), (57.7, .55, [(0, .55, 76), (.6, 1.1, 71)]), (96.2, .55, [(0, .7, 69), (.75, 1.5, 76)])): suma(flauta, pan(soplo(N_, v), .15), a_reel(t0))
seco = cuerda * .95 + lamina * .80 + parche * .85 + flauta * .70 + bajo * .9; m = seco + reverb(cuerda * .45 + lamina * .75 + parche * .30 + flauta, 3.6) * .55; t = np.arange(n) / SR
m *= (np.clip(t / .6, 0, 1) * np.clip((FIN - t) / .9, 0, 1))[:, None]; m = filtro(filtro(m, 32, "high"), 13500); m /= np.abs(m).max() / .7; sf.write(R / "audio" / "pistas" / "musica.wav", m, SR, subtype="PCM_24"); print("música", m.shape, "rms %.1f dB" % (20 * np.log10(np.sqrt((m ** 2).mean()))))
