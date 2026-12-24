"""Mezcla de audio del reel: narración, partitura original y efectos, sincronizados con la línea de tiempo.

Lee src/data/timeline.json, src/data/cues.json y src/data/plan.json (los mismos tiempos que usan las escenas) y la
biblioteca de audio-src/lib (tools/sonidos.py). Escribe:
  public/audio/mezcla.flac                          mezcla final, -14 LUFS integrados y picos reales bajo -1 dBTP
  audio-src/stems/{narracion,musica,efectos}.flac   stems con la misma ganancia final, para editar
Uso: python tools/mezcla.py
"""
import json
import pathlib
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIB = ROOT / 'audio-src' / 'lib'
SR = 48000
TL = json.loads((ROOT / 'src/data/timeline.json').read_text())
CUES = json.loads((ROOT / 'src/data/cues.json').read_text())
SPAN = {s['id']: (s['from'], s['to']) for s in TL['scenes']}
N = int(TL['totalSeconds'] * SR)
RNG = np.random.default_rng(2008)

NOMBRES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
HZ = {f'{n}{o}': 440 * 2 ** ((i - 9) / 12 + (o - 4)) for i, n in enumerate(NOMBRES) for o in range(0, 7)}


def cue(escena, k):
    return SPAN[escena][0] + CUES[escena][k]


def en(escena, s):
    """segundo absoluto a partir de un tiempo relativo a la escena"""
    return SPAN[escena][0] + s


def db(x):
    return 10 ** (x / 20)


_cache = {}


def load(nombre):
    if nombre not in _cache:
        x, sr = sf.read(LIB / f'{nombre}.wav', dtype='float32', always_2d=True)
        assert sr == SR, nombre
        _cache[nombre] = x.mean(axis=1)
    return _cache[nombre]


def velocidad(x, r):
    """cambio de velocidad y altura por interpolación lineal"""
    n = int(len(x) / r)
    return np.interp(np.arange(n) * r, np.arange(len(x)), x).astype(np.float32)


def bucle(nombre, dur, cruce=0.6):
    """repite un ambiente con fundido cruzado hasta cubrir dur"""
    x = load(nombre)
    k = int(cruce * SR)
    sal = x.copy()
    w = np.sqrt(np.linspace(0, 1, k, dtype=np.float32))
    while len(sal) < dur * SR:
        sal = np.concatenate([sal[:-k], sal[-k:] * w[::-1] + x[:k] * w, x[k:]])
    return sal[: int(dur * SR)]


def filtra(x, banda, tipo='band', orden=2):
    sos = signal.butter(orden, banda, btype=tipo, fs=SR, output='sos')
    return signal.sosfilt(sos, x, axis=0).astype(np.float32)


class Bus:
    def __init__(self):
        self.x = np.zeros((N, 2), dtype=np.float32)

    def pon(self, s, t, gain=0.0, pan=0.0, entra=0.0, sale=0.0, largo=None, pico=False):
        """coloca una señal; con pico=True, t es el instante del máximo y no el del comienzo"""
        s = np.asarray(s, dtype=np.float32)
        if largo is not None:
            s = s[: int(largo * SR)]
        if pico:
            t -= int(np.argmax(np.abs(s if s.ndim == 1 else s.mean(axis=1)))) / SR
        if s.ndim == 1:
            a = (pan + 1) * np.pi / 4
            s = np.stack([s * np.cos(a), s * np.sin(a)], axis=1) * np.sqrt(2)
        s = s * db(gain)
        if entra:
            k = min(len(s), int(entra * SR))
            s[:k] *= np.linspace(0, 1, k)[:, None] ** 2
        if sale:
            k = min(len(s), int(sale * SR))
            s[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
        i = int(round(t * SR))
        if i < 0:
            s, i = s[-i:], 0
        j = min(N, i + len(s))
        if j > i:
            self.x[i:j] += s[: j - i]


# ---------------------------------------------------------------- síntesis propia
def colchon(notas, dur, ataque=1.0, suelta=1.4, brillo=0.4, semilla=0):
    """cuerdas suaves: parciales con desafinación lenta, en estéreo"""
    r = np.random.default_rng(semilla)
    t = np.arange(int(dur * SR)) / SR
    sal = np.zeros((len(t), 2))
    for n in notas:
        for ch, d in ((0, -0.0025), (1, 0.0025)):
            for v in (-1, 0, 1):
                f = HZ[n] * (1 + d * v + 0.0008 * r.standard_normal())
                fase = 2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * (0.13 + 0.06 * r.random()) * t + r.random() * 6)
                for h in range(1, 7):
                    sal[:, ch] += np.exp(-(h - 1) * (1.2 - brillo)) / h * np.sin(h * fase + r.random() * 6.28)
    env = np.minimum(1, t / ataque) * np.clip((dur - t) / suelta, 0, 1)
    sal *= (env ** 1.5)[:, None] / (len(notas) * 9)
    return filtra(sal, 1700 + brillo * 2600, 'low')


def flauta(f, dur, semilla=0):
    """tono de aire: fundamental con vibrato tardío, armónicos débiles y soplo filtrado"""
    r = np.random.default_rng(semilla)
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - 0.35) / 0.5, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    soplo = filtra(r.standard_normal(len(t)), [f * 0.8, f * 3.2]) * 0.35
    env = np.clip(t / 0.13, 0, 1) * np.clip((dur - t) / 0.35, 0, 1)
    return ((0.55 * (np.sin(ph) + 0.2 * np.sin(2 * ph + 0.4) + 0.06 * np.sin(3 * ph + 1.1)) + soplo) * env * 0.5).astype(np.float32)


def olla(f=92.0, abre=0.5, semilla=0):
    """percusión que imita el aire de una olla de barro: resonancia que sube al destapar la boca, más el golpe de la palma"""
    r = np.random.default_rng(semilla)
    t = np.arange(int(0.55 * SR)) / SR
    fr = f * (1 + abre * (1 - np.exp(-t / 0.05)))
    cuerpo = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.15)
    pared = sum(a * np.sin(2 * np.pi * g * t + r.random() * 6) * np.exp(-t / d) for g, a, d in ((620, 0.12, 0.03), (1140, 0.09, 0.02), (1870, 0.05, 0.014)))
    palma = filtra(r.standard_normal(len(t)) * np.exp(-t / 0.006), [300, 2600]) * 0.6
    return ((cuerpo + pared + palma) * np.clip(t / 0.002, 0, 1) * np.clip((0.55 - t) / 0.1, 0, 1) * 0.6).astype(np.float32)


def tiesto(f=2100.0, cae=0.035, semilla=0):
    """choque de dos fragmentos de cerámica: modos inarmónicos muy cortos y un poco de polvo"""
    r = np.random.default_rng(semilla)
    t = np.arange(int(cae * 9 * SR)) / SR
    x = np.zeros(len(t))
    for q, a in ((1, 1), (1.47, 0.7), (2.09, 0.55), (2.56, 0.35), (3.41, 0.22)):
        x += a * np.sin(2 * np.pi * f * q * (1 + 0.02 * r.standard_normal()) * t + r.random() * 6) * np.exp(-t / (cae / q ** 0.7))
    x += 0.8 * filtra(r.standard_normal(len(t)) * np.exp(-t / 0.004), [1500, 9000])
    return (x * np.clip(t / 0.0006, 0, 1) * 0.24).astype(np.float32)


def raspa(dur, banda=(900, 5200), semilla=0, vaiven=9.0):
    """fricción de una punta sobre barro húmedo"""
    r = np.random.default_rng(semilla)
    t = np.arange(int(dur * SR)) / SR
    grano = np.interp(t, np.arange(0, dur + 0.02, 0.006), 0.35 + 0.65 * r.random(len(np.arange(0, dur + 0.02, 0.006))))
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.5 * (0.75 + 0.25 * np.sin(2 * np.pi * vaiven * t))
    return (filtra(r.standard_normal(len(t)), list(banda)) * grano * env * 0.3).astype(np.float32)


def gliss(f0, f1, dur, armonicos=3):
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / dur)) / SR
    return (sum(np.sin(h * ph) / h ** 1.6 for h in range(1, armonicos + 1)) * 0.3).astype(np.float32)


def sala(seg=2.4, semilla=1):
    r = np.random.default_rng(semilla)
    t = np.arange(int(seg * SR)) / SR
    ir = filtra(r.standard_normal((len(t), 2)) * np.exp(-t / (seg / 6.9))[:, None], 4800, 'low', 1)
    ir[: int(0.012 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(axis=0))


def lluvia(sfx, t0, t1, n, gain, f=(1500, 3600), curva=1.0, pan=0.5):
    """varios choques de tepalcates repartidos entre t0 y t1; curva > 1 los concentra al final"""
    for k in range(n):
        u = ((k + RNG.random()) / n) ** (1 / curva)
        sfx.pon(tiesto(RNG.uniform(*f), RNG.uniform(0.018, 0.05), 500 + k), t0 + (t1 - t0) * u, gain + RNG.uniform(-6, 0), RNG.uniform(-pan, pan))


def fractura(sfx, t, gain=0.0):
    """transición de grietas"""
    sfx.pon(load('whoosh_suave'), t + 0.05, gain - 12, pico=True)
    sfx.pon(velocidad(load('quiebre'), 0.62), t, gain - 13, pico=True, sale=0.4)
    lluvia(sfx, t - 0.05, t + 0.55, 9, gain - 15)


# ---------------------------------------------------------------- partitura
# acorde: (colchón, bajo, arpegio)
ACORDES = {
    'Gm': (['G2', 'D3', 'Bb3'], 'G1', ['G4', 'Bb4', 'D5', 'Bb4', 'G4', 'D4', 'F4', 'D4']),
    'Eb': (['Eb3', 'G3', 'Bb3'], 'Eb2', ['G4', 'Bb4', 'Eb5', 'Bb4', 'G4', 'D4', 'F4', 'G4']),
    'Bb': (['Bb2', 'D3', 'F3'], 'Bb1', ['F4', 'Bb4', 'D5', 'Bb4', 'F4', 'D4', 'F4', 'Bb4']),
    'F': (['F2', 'C3', 'A3'], 'F2', ['F4', 'A4', 'C5', 'A4', 'F4', 'C5', 'A4', 'F4']),
    'Cm': (['C3', 'Eb3', 'G3'], 'C2', ['G4', 'C5', 'Eb5', 'C5', 'G4', 'D4', 'F4', 'G4']),
    'D': (['D3', 'A3', 'D4'], 'D2', ['A4', 'D5', 'A4', 'G4', 'A4', 'D5', 'C5', 'A4']),
    'G': (['G2', 'D3', 'B3'], 'G1', ['G4', 'B4', 'D5', 'G5']),
}


def pulso(musica, t0, L, nivel, k):
    """un medio compás (dos tiempos): olla de barro, tambor, sonaja y bloque según el nivel"""
    b = L / 2
    musica.pon(olla(82, 0.25, k), t0, -9)
    if nivel >= 2:
        musica.pon(load('tambor'), t0, -15 if k % 2 == 0 else -21)
        musica.pon(olla(104, 0.8, k + 40), t0 + 0.75 * b, -15, 0.18)
        musica.pon(olla(92, 0.5, k + 80), t0 + 1.5 * b, -12, -0.15)
    if nivel >= 3:
        musica.pon(load('conga'), t0 + b, -16, 0.25)
        for j in range(4):
            musica.pon(load('sonaja'), t0 + j * b / 2, -25 + (4 if j % 2 else 0), 0.42)
        if k % 2:
            musica.pon(load('bloque'), t0 + 1.25 * b, -25, -0.4)


def seccion(musica, escena, progresion, nivel, inst='kalimba', brillo=0.35, desde=0.0, hasta=None, gan=0.0):
    """reparte la progresión en medios compases que caben enteros en la escena"""
    a, fin = SPAN[escena]
    a += desde
    fin = a - desde + hasta if hasta is not None else fin
    L = (fin - a) / len(progresion)
    for k, ac in enumerate(progresion):
        t0 = a + k * L
        base, bajo, arp = ACORDES[ac]
        if k == 0 or progresion[k - 1] != ac:
            n = 1
            while k + n < len(progresion) and progresion[k + n] == ac:
                n += 1
            musica.pon(colchon(base, n * L + 1.1, 0.7, 1.1, brillo, k), t0 - 0.25, gan)
        musica.pon(load(f'bass_{bajo}'), t0, -8 + gan)
        pasos = [0, 1, 1.5] if nivel == 1 else [0, 0.5, 1, 1.5]
        for j, p in enumerate(pasos):
            nota = arp[(k * 4 + j) % len(arp)]
            ruta = f'{inst}_{nota}'
            if (LIB / f'{ruta}.wav').exists():
                musica.pon(load(ruta), t0 + p * L / 2, -16 + (3 if p == 0 else 0) + gan, 0.35 * np.sin(k * 1.7 + j))
        pulso(musica, t0, L, nivel, k)
    return L


def melodia(musica, t, notas, gain=-16, pan=0.1, semilla=0):
    for k, (n, d) in enumerate(notas):
        musica.pon(flauta(HZ[n], d + 0.28, semilla + k), t, gain, pan)
        t += d


def arpa(musica, t, notas, paso=0.1, gain=-14):
    for k, n in enumerate(notas):
        musica.pon(load(f'harp_{n}'), t + k * paso, gain - 0.7 * k, -0.4 + 0.8 * k / max(1, len(notas) - 1))


def compone(musica, sfx):
    # I · excavación: aire, brocha y tierra; el fragmento sube y la vasija se arma
    a, b = SPAN['s1']
    sfx.pon(bucle('viento', b - a + 1), a, -19, entra=0.6, sale=1.2)
    musica.pon(colchon(['G2', 'D3'], 5.8, 1.4, 1.6, 0.08, 1), a, 2)
    musica.pon(load('golpe_ancho'), a + 0.05, -17, largo=3.5, sale=2)
    for k, t in enumerate((0.25, 0.78, 1.32, 1.86)):
        sfx.pon(load('brocha'), a + t, -8 - k * 0.6, -0.15 + 0.1 * k)
        sfx.pon(raspa(0.34, (1400, 7000), k, 14), a + t, -20, -0.1 + 0.1 * k)
    sube, arma, titulo = cue('s1', 'sube'), cue('s1', 'arma'), cue('s1', 'titulo')
    sfx.pon(load('tierra'), sube + 0.05, -10, pico=True)
    for k in range(7):
        sfx.pon(velocidad(load('grava'), RNG.uniform(1.1, 1.7)), sube + 0.1 + k * 0.17, -24 - k, RNG.uniform(-0.4, 0.4), largo=0.35, sale=0.1)
    for k in range(4):
        musica.pon(olla(82, 0.25, k), a + 0.75 + k * 1.1, -14)
    musica.pon(colchon(['G2', 'Bb2', 'D3', 'F3'], titulo - arma + 1.4, 1.4, 0.7, 0.4, 2), arma - 0.3, 1)
    lluvia(sfx, arma, titulo - 0.05, 34, -13, curva=1.8)
    sfx.pon(load('aliento'), titulo - 1.5, -14, largo=1.5)
    sfx.pon(tiesto(980, 0.09, 7), titulo, -8)
    musica.pon(load('golpe_ancho'), titulo, -13, pico=True, sale=1.5)
    musica.pon(load('bowl_G3'), titulo, -13)
    musica.pon(colchon(['G2', 'D3', 'G3', 'Bb3'], b - titulo + 0.6, 0.3, 0.9, 0.5, 3), titulo, 2)
    arpa(musica, titulo + 0.05, ['G3', 'D4', 'G4', 'Bb4', 'D5', 'G5'])

    # II · usos: cuatro piezas con corte a tiempo, cocina, ceremonia y vasija que se rompe
    a, b = SPAN['s2']
    rompe = cue('s2', 'rompe')
    fractura(sfx, a)
    seccion(musica, 's2', ['Gm', 'Gm', 'Eb', 'Eb', 'Bb', 'Bb', 'F', 'F'], 2, 'kalimba', hasta=CUES['s2']['rompe'] - 0.65)
    for t, pan in ((0.75, -0.3), (1.5, 0.3), (2.25, -0.2)):
        sfx.pon(load('papel'), a + t, -14, pan)
        sfx.pon(tiesto(1500, 0.05, int(t * 10)), a + t, -17, pan)
    sfx.pon(bucle('fuego', 3.5), en('s2', 2.9), -13, -0.1, entra=0.3, sale=0.5)
    sfx.pon(velocidad(load('taza'), 0.6), cue('s2', 'almacenar'), -14, 0.3)
    musica.pon(load('bowl_D4'), en('s2', 6.0), -16)
    sfx.pon(load('aliento'), rompe - 1.5, -15, largo=1.5)
    sfx.pon(velocidad(load('quiebre'), 0.8), rompe, -4, pico=True)
    sfx.pon(load('golpe'), rompe, -8, pico=True)
    lluvia(sfx, rompe + 0.02, rompe + 1.5, 26, -11, curva=0.6, pan=0.8)
    musica.pon(load('golpe_ancho'), rompe, -17, pico=True, sale=1.5)
    musica.pon(colchon(['Eb3', 'G3', 'D4'], b - rompe + 0.6, 0.6, 1.0, 0.3, 21), rompe, 1)
    for k, n in enumerate(['D5', 'Bb4', 'G4', 'F4', 'D4']):
        musica.pon(load(f'kalimba_{n}'), rompe + 0.55 + k * 0.42, -15 - k * 0.5, -0.3 + 0.15 * k)
    sfx.pon(load('caida_aire'), rompe + 0.2, -18)

    # III · cronología: el pulso crece con la línea del tiempo
    a, b = SPAN['s3']
    seccion(musica, 's3', ['Gm', 'Gm', 'F', 'F', 'Eb', 'Eb', 'Bb', 'Bb', 'F', 'F', 'Gm'], 3, 'marimba', 0.45)
    sfx.pon(load('whoosh_suave'), a, -14, pico=True)
    for k in ('forma', 'material', 'decoracion'):
        sfx.pon(tiesto(1250, 0.06, len(k)), cue('s3', k), -12)
        sfx.pon(load('papel'), cue('s3', k) - 0.05, -17)
    sfx.pon(raspa(1.0, (1800, 6500), 31, 5), en('s3', 0.9), -20, -0.2)
    L = cue('s3', 'linea')
    sfx.pon(raspa(0.9, (2200, 7500), 32, 3), L - 0.1, -21)
    for k in range(3):
        sfx.pon(load('whoosh_suave'), L + 0.15 + k * 1.55, -15, 0.3 - 0.3 * k, pico=True)
        musica.pon(load(f"vibes_{['G4', 'Bb4', 'D5'][k]}"), L + 0.35 + k * 1.55, -15)
    F = cue('s3', 'final')
    sfx.pon(load('whoosh_grave'), F + 0.4, -14, pico=True)
    for k in range(3):
        sfx.pon(tiesto(1500 + 260 * k, 0.05, 60 + k), F + 1.0 + 0.22 * k, -14, -0.4 + 0.4 * k)

    # IV · mapa
    a, b = SPAN['s4']
    seccion(musica, 's4', ['Eb', 'Eb', 'Bb', 'Bb', 'F', 'F', 'Gm', 'Gm'], 3, 'kalimba', 0.5)
    sfx.pon(load('whoosh_largo'), a + 0.2, -13, pico=True)
    sfx.pon(bucle('viento', 9.0), a, -24, entra=0.8, sale=0.8)
    for k, r in enumerate(('altiplano', 'golfo', 'oaxaca')):
        t = cue('s4', r)
        sfx.pon(load('tambor'), t, -11, pico=True)
        sfx.pon(load('grava'), t + 0.05, -19, [-0.3, 0.4, 0][k], largo=0.6, sale=0.2)
        sfx.pon(tiesto(1700, 0.05, 70 + k), t + 0.45, -15, [-0.3, 0.4, 0][k])
        musica.pon(load(f"harp_{['G4', 'Bb4', 'D5'][k]}"), t, -13)
    melodia(musica, en('s4', 1.5), [('D5', 1.1), ('F5', 1.1), ('G5', 0.75), ('F5', 0.75), ('D5', 2.2)], -20, 0.2, 40)

    # V · manufactura: manos, molde, rollo y fuego
    a, b = SPAN['s5']
    seccion(musica, 's5', ['Gm', 'Gm', 'Cm', 'Cm', 'Eb', 'Eb', 'F', 'F', 'D', 'D'], 3, 'marimba', 0.4)
    sfx.pon(load('whoosh_suave'), a, -15, pico=True)
    frote = filtra(load('frotar'), [150, 2600])
    for k in range(2):
        sfx.pon(frote, a + 0.2 + k * 2.6, -10, [-0.15, 0.15][k], entra=0.3, sale=0.5)
    for k in range(5):
        sfx.pon(filtra(velocidad(load('manos_barro'), RNG.uniform(0.8, 1.1)), 2200, 'low'), a + 0.5 + k * 0.95, -15, RNG.uniform(-0.3, 0.3), sale=0.1)
    m = cue('s5', 'abre')
    sfx.pon(filtra(load('manos_barro'), 1800, 'low'), m, -9, 0.1)
    sfx.pon(tiesto(620, 0.07, 81), m + 0.45, -12, 0.3)
    r0, r1 = cue('s5', 'rollo0'), cue('s5', 'rollo1')
    sfx.pon(frote, r0, -9, 0.15, entra=0.2, sale=0.4, largo=r1 - r0 + 0.4)
    c = cue('s5', 'coccion')
    sfx.pon(load('llamarada'), c + 0.2, -11, pico=True)
    sfx.pon(bucle('fuego', b - c + 0.6), c, -9, entra=0.15, sale=0.7)

    # VI · decoración: fotografías con luz de museo y cuatro técnicas a tiempo
    a, b = SPAN['s6']
    tec = [CUES['s6'][k] for k in ('incision', 'policromia', 'calado', 'pastillaje')]
    seccion(musica, 's6', ['Gm', 'Gm', 'Eb', 'Eb', 'Cm', 'Cm', 'D', 'D'], 2, 'marimba', 0.4, hasta=tec[0] - 0.2)
    seccion(musica, 's6', ['Gm', 'Bb', 'F', 'Gm'], 3, 'kalimba', 0.5, desde=tec[0] - 0.2)
    musica.pon(load('bowl_G3'), a, -17)
    for t in (1.42, 4.85, 6.95):
        sfx.pon(load('papel'), a + t, -14, 0.2)
    sfx.pon(load('whoosh_suave'), a + 3.4, -16, pico=True)
    melodia(musica, en('s6', 1.0), [('G5', 1.1), ('F5', 0.6), ('D5', 1.5), ('C5', 0.8), ('D5', 1.9)], -20, -0.1, 60)
    sfx.pon(raspa(1.0, (1000, 5200), 91, 7), a + tec[0] - 0.15, -9, 0.15)
    sfx.pon(load('brocha'), a + tec[1] - 0.05, -11, -0.1)
    sfx.pon(load('brocha'), a + tec[1] + 0.45, -13, 0.15)
    for k in range(5):
        sfx.pon(tiesto(900 + 90 * k, 0.03, 95 + k), a + tec[2] - 0.05 + 0.13 * k, -11, -0.3 + 0.15 * k)
    for k in range(5):
        sfx.pon(filtra(load('golpe'), 1200, 'low'), a + tec[3] - 0.05 + 0.18 * k, -9, -0.2 + 0.1 * k)
        sfx.pon(filtra(velocidad(load('manos_barro'), 1.5), 2400, 'low'), a + tec[3] - 0.05 + 0.18 * k, -20)
    sfx.pon(load('aliento'), b - 1.5, -17, largo=1.5)

    # VII · laboratorio: la percusión se retira; pulso de vibráfono y electrones
    a, b = SPAN['s7']
    cr, le, lu = cue('s7', 'cristal'), cue('s7', 'lector'), cue('s7', 'luz')
    sfx.pon(bucle('zumbido', b - a + 0.6), a - 0.2, -22, entra=0.5, sale=0.8)
    sfx.pon(load('interruptor'), a + 0.12, -14, 0.3)
    prog = ['Gm', 'Gm', 'Eb', 'Eb', 'Cm', 'Cm', 'F', 'F', 'Gm', 'Gm']
    L = (b - a) / len(prog)
    for k, ac in enumerate(prog):
        base, bajo, arp = ACORDES[ac]
        if k % 2 == 0:
            musica.pon(colchon(base, 2 * L + 1.2, 0.8, 1.2, 0.2, 70 + k), a + k * L - 0.25, 1)
            musica.pon(load(f'bass_{bajo}'), a + k * L, -10)
        musica.pon(olla(82, 0.2, k), a + k * L, -15)
        for j in range(4):
            n = arp[(k * 4 + j) % len(arp)]
            if (LIB / f'vibes_{n}.wav').exists():
                musica.pon(load(f'vibes_{n}'), a + (k + j / 4) * L, -22 + (3 if j == 0 else 0), 0.5 * np.sin(k + j * 2.1), largo=1.6, sale=0.8)
    musica.pon(load('bowl_D4'), cue('s7', 'termino'), -14)
    sfx.pon(load('whoosh_grave'), cr, -11, pico=True)
    for k in range(18):
        sfx.pon(velocidad(load('vidrio'), RNG.uniform(1.2, 2.2)), cr + 0.7 + k * 0.17 + RNG.random() * 0.08, -23 - RNG.random() * 5, RNG.uniform(-0.8, 0.8))
    sfx.pon(load('interruptor'), le + 0.1, -13, -0.2)
    sfx.pon(gliss(90, 520, lu - le, 4), le + 0.05, -25, entra=1.2, sale=0.12)
    sfx.pon(load('destellos'), lu - 0.1, -15, entra=0.15, sale=0.9, largo=b - lu + 0.4)
    musica.pon(load('bowl_G3'), lu, -14)
    for k in range(20):
        sfx.pon(tiesto(RNG.uniform(3800, 6400), 0.012, 200 + k), lu + RNG.random() ** 1.4 * 1.3, -23 - RNG.random() * 5, RNG.uniform(-0.5, 0.5))

    # VIII · cierre: montaje, regreso al fragmento, silencio y marca en sol mayor
    a, b = SPAN['s8']
    fractura(sfx, a, -1)
    seccion(musica, 's8', ['Eb', 'Eb', 'Bb', 'Bb', 'F', 'F', 'Gm', 'Gm'], 3, 'marimba', 0.55, hasta=CUES['s8']['regreso'] - 0.05)
    melodia(musica, en('s8', 0.6), [('G5', 1.0), ('F5', 1.0), ('D5', 1.9), ('F5', 1.0), ('G5', 1.9)], -19, 0.1, 80)
    sfx.pon(load('whoosh_largo'), a + 1.2, -18, pico=True)
    for t in (CUES['s8']['fotos'], 5.5, 6.65):
        sfx.pon(load('papel'), a + t, -14)
        sfx.pon(tiesto(1400, 0.05, int(t * 7)), a + t, -16)
    reg, neg, fra, mar = (cue('s8', k) for k in ('regreso', 'negro', 'frase', 'marca'))
    sfx.pon(load('caida_grave'), reg, -14)
    sfx.pon(bucle('viento', 3.6), reg - 0.3, -17, entra=0.5, sale=1.6)
    sfx.pon(bucle('grillos', 3.4), reg - 0.2, -31, entra=0.8, sale=1.4)
    musica.pon(colchon(['Eb3', 'G3', 'Bb3'], fra - reg + 0.8, 0.5, 1.0, 0.25, 90), reg - 0.1, 1)
    musica.pon(colchon(['C3', 'G3', 'D4'], mar - fra + 0.7, 0.8, 0.9, 0.3, 91), fra - 0.2, 1)
    for k, (n, d) in enumerate([('Bb4', 0.55), ('D5', 1.1), ('C5', 0.6), ('Bb4', 0.75), ('G4', 0.75), ('A4', 0.9)]):
        musica.pon(load(f'piano_{n}'), reg + 0.35 + sum(x for _, x in [('', 0.55), ('', 1.1), ('', 0.6), ('', 0.75), ('', 0.75), ('', 0.9)][:k]), -11)
    sfx.pon(tiesto(1150, 0.1, 300), fra - 0.05, -13)
    musica.pon(load('golpe_ancho'), mar, -15, pico=True, sale=1.5)
    musica.pon(load('bass_G1'), mar, -7)
    musica.pon(load('bowl_G3'), mar, -12)
    musica.pon(colchon(['G2', 'D3', 'G3', 'B3'], b - mar + 0.3, 0.6, 2.2, 0.45, 95), mar - 0.15, 2)
    arpa(musica, mar + 0.05, ['G3', 'D4', 'G4', 'B4', 'D5', 'G5'], 0.12)
    for n in ('G3', 'B3', 'D4', 'G4'):
        musica.pon(load(f'piano_{n}'), mar + 1.55, -17)


# ---------------------------------------------------------------- mezcla
def voz():
    v = Bus()
    for n in TL['narration']:
        ruta = ROOT / 'audio-src' / 'narracion' / f"{n['id']}.mp3"
        crudo = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ruta), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        x = filtra(np.frombuffer(crudo, dtype=np.float32), 75, 'high')
        # un poco de cuerpo en graves medios y menos dureza en 6 kHz
        x = x + 0.12 * filtra(x, [150, 320]) - 0.12 * filtra(x, [5200, 7800])
        v.pon(x, n['fileStart'])
    return v


def envolvente(x, sube=0.04, baja=0.4):
    """seguidor de la voz para atenuar música y efectos"""
    hop = 480
    m = np.sqrt(np.add.reduceat(x.mean(axis=1) ** 2, np.arange(0, len(x), hop)) / hop)
    sal = np.zeros_like(m)
    ks, kb = np.exp(-hop / (sube * SR)), np.exp(-hop / (baja * SR))
    s = 0.0
    for i, f in enumerate(m):
        k = ks if f > s else kb
        s = k * s + (1 - k) * f
        sal[i] = s
    return np.interp(np.arange(len(x)), np.arange(len(sal)) * hop, sal)


def mide(ruta):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(ruta), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    fin = r[r.rfind('Summary:'):]
    return float(fin.split('I:')[1].split('LUFS')[0]), float(fin.split('Peak:')[1].split('dBFS')[0])


def main():
    v = voz()
    musica, sfx = Bus(), Bus()
    compone(musica, sfx)

    ir = sala()
    hum = np.stack([signal.fftconvolve(musica.x[:, c] + 0.4 * sfx.x[:, c], ir[:, c])[:N] for c in range(2)], axis=1).astype(np.float32)
    musica.x = musica.x * 0.82 + hum * 0.36
    # hueco para la voz en la zona de su fundamental y primeros armónicos
    musica.x -= 0.32 * filtra(musica.x, [180, 480], orden=1)

    env = envolvente(v.x)
    act = np.clip(env / (env.max() * 0.18), 0, 1)
    musica.x *= (1 - act * (1 - db(-7.5)))[:, None]
    sfx.x *= (1 - act * (1 - db(-4)))[:, None]

    stems = {'narracion': v.x, 'musica': musica.x * db(-2.0), 'efectos': sfx.x * db(3.5)}
    k = int(0.6 * SR)
    for x in stems.values():
        x[-k:] *= np.linspace(1, 0, k)[:, None]
    mezcla = sum(stems.values())

    tmp = ROOT / 'audio-src' / 'premezcla.wav'
    sf.write(tmp, mezcla, SR, subtype='FLOAT')
    I, _ = mide(tmp)
    sal = ROOT / 'public' / 'audio' / 'mezcla.flac'
    sal.parent.mkdir(parents=True, exist_ok=True)
    g = -14.0 - I
    for _ in range(2):  # el limitador baja un poco la sonoridad: se corrige en la segunda pasada
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit={db(-1.8):.4f}:attack=3:release=60:level=false,aresample={SR}', '-c:a', 'flac', '-sample_fmt', 's32', str(sal)], check=True)
        I2, tp = mide(sal)
        g += -14.0 - I2
    carpeta = ROOT / 'audio-src' / 'stems'
    carpeta.mkdir(exist_ok=True)
    for nombre, x in stems.items():
        sf.write(carpeta / f'{nombre}.flac', np.clip(x * db(g), -1, 1), SR, subtype='PCM_24')
    tmp.unlink()
    print(json.dumps({'lufs': I2, 'pico_real_dbtp': tp, 'ganancia_db': round(g, 2), 'duracion_s': round(len(mezcla) / SR, 3)}))


if __name__ == '__main__':
    main()
