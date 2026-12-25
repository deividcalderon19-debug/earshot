"""Mezcla de audio del reel: narración, partitura original y efectos, sincronizados con la línea de tiempo.

Lee src/data/timeline.json (los mismos tiempos que usan las escenas) y la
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
SPAN = {s['id']: (s['from'], s['to']) for s in TL['scenes']}
N = int(TL['totalSeconds'] * SR)
RNG = np.random.default_rng(1990)

NOMBRES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
HZ = {f'{n}{o}': 440 * 2 ** ((i - 9) / 12 + (o - 4)) for i, n in enumerate(NOMBRES) for o in range(0, 7)}


def palabra(escena, texto):
    """instante absoluto en que la voz pronuncia una palabra"""
    return next(w['t0'] for w in TL['words'] if w['scene'] == escena and w['text'].lower().startswith(texto.lower()))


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


def cuerda(f, dur, semilla=0, brillo=1700):
    """violonchelo sintético: diente de sierra suavizado, vibrato tardío y arco con ataque lento"""
    r = np.random.default_rng(semilla)
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.0048 * np.sin(2 * np.pi * 5.3 * t + r.random()) * np.clip((t - 0.3) / 0.6, 0, 1) + 0.0012 * np.interp(t, np.arange(0, dur + 0.2, 0.08), r.standard_normal(len(np.arange(0, dur + 0.2, 0.08))))
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    x = sum(np.sin(h * ph + r.random() * 6) / h ** 1.15 for h in range(1, 15) if h * f < 7000)
    # cuerpo del instrumento: dos resonancias anchas
    x = filtra(x, brillo, 'low', 1) + 0.5 * filtra(x, [220, 420]) + 0.25 * filtra(x, [900, 1500])
    arco = filtra(r.standard_normal(len(t)), [1200, 4200]) * 0.05
    env = np.clip(t / 0.16, 0, 1) ** 1.4 * np.clip((dur - t) / 0.3, 0, 1)
    return ((x * 0.22 + arco) * env * 0.5).astype(np.float32)


def sala(seg=2.4, semilla=1):
    r = np.random.default_rng(semilla)
    t = np.arange(int(seg * SR)) / SR
    ir = filtra(r.standard_normal((len(t), 2)) * np.exp(-t / (seg / 6.9))[:, None], 4800, 'low', 1)
    ir[: int(0.012 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(axis=0))


# ---------------------------------------------------------------- partitura
# acorde: (colchón, bajo, arpegio)
ACORDES = {
    'Dm': (['D3', 'A3', 'F3'], 'D2', ['D4', 'A4', 'D5', 'F5', 'A4', 'D5', 'E5', 'D5']),
    'Bb': (['Bb2', 'F3', 'D4'], 'Bb1', ['D4', 'F4', 'Bb4', 'D5', 'F4', 'Bb4', 'C5', 'Bb4']),
    'F': (['F2', 'C3', 'A3'], 'F2', ['C4', 'F4', 'A4', 'C5', 'F4', 'A4', 'G4', 'A4']),
    'C': (['C3', 'G3', 'E4'], 'C2', ['C4', 'E4', 'G4', 'C5', 'E4', 'G4', 'D5', 'C5']),
    'Gm': (['G2', 'D3', 'Bb3'], 'G1', ['D4', 'G4', 'Bb4', 'D5', 'G4', 'Bb4', 'A4', 'G4']),
    'A': (['A2', 'E3', 'C#4'], 'A1', ['C#4', 'E4', 'A4', 'C#5', 'E4', 'A4', 'B4', 'A4']),
    'D': (['D3', 'A3', 'F#4'], 'D2', ['D4', 'F#4', 'A4', 'D5', 'F#4', 'A4', 'E5', 'D5']),
}
# célula que recorre todo el reel: re, fa, mi, la (sube una tercera, cede y cae una quinta)
TEMA = [('D5', 1.0), ('F5', 1.0), ('E5', 1.0), ('A4', 2.0)]


def nota(musica, inst, n, t, gain, pan=0.0, **k):
    if (LIB / f'{inst}_{n}.wav').exists():
        musica.pon(load(f'{inst}_{n}'), t, gain, pan, **k)


def seccion(musica, t0, t1, progresion, inst='piano', patron=(0, 0.5, 1, 1.5), gan=0.0, brillo=0.3, bajo=-9, colch=0.0, semilla=0):
    """reparte la progresión en medios compases (dos tiempos) que caben enteros entre t0 y t1; devuelve su duración"""
    L = (t1 - t0) / len(progresion)
    for k, ac in enumerate(progresion):
        t = t0 + k * L
        base, grave, arp = ACORDES[ac]
        if k == 0 or progresion[k - 1] != ac:
            n = 1
            while k + n < len(progresion) and progresion[k + n] == ac:
                n += 1
            musica.pon(colchon(base, n * L + 1.2, 0.8, 1.2, brillo, semilla + k), t - 0.25, colch + gan)
        if bajo is not None:
            nota(musica, 'bajo', grave, t, bajo + gan)
        for j, p in enumerate(patron):
            nota(musica, inst, arp[(k * len(patron) + j) % len(arp)], t + p * L / 2, -14 + (2.5 if p == 0 else 0) + gan + RNG.uniform(-1.2, 0.4), 0.32 * np.sin(k * 1.7 + j))
    return L


def percute(musica, t0, L, n, nivel):
    for k in range(n):
        t, b = t0 + k * L, L / 2
        musica.pon(load('bombo_suave'), t, -9)
        if nivel >= 2:
            musica.pon(load('tambor'), t + 1.5 * b, -15, -0.2)
            musica.pon(load('escobilla'), t + b, -19, 0.2)
        if nivel >= 3:
            musica.pon(load('tom'), t, -14, -0.15)
            for j in range(4):
                musica.pon(load('tambor'), t + j * b / 2, -20 + (4 if j == 3 else 0), 0.35)


def tema(musica, t, paso, inst='piano', gain=-8, notas=TEMA, pan=0.0):
    for n, d in notas:
        nota(musica, inst, n, t, gain, pan)
        t += d * paso


def canto(musica, t, notas, gain=-15, pan=0.0, semilla=0):
    for k, (n, d) in enumerate(notas):
        musica.pon(cuerda(HZ[n], d + 0.22, semilla + k), t, gain, pan)
        t += d


def arpa(musica, t, notas, paso=0.1, gain=-13):
    for k, n in enumerate(notas):
        nota(musica, 'arpa', n, t + k * paso, gain - 0.6 * k, -0.4 + 0.8 * k / max(1, len(notas) - 1))


def hoja(sfx, t, gain=-9, pan=0.0, r=1.0):
    """vuelta de página que abre cada escena; t es el instante en que la hoja cae"""
    sfx.pon(velocidad(load('hoja'), r), t - 0.42, gain, pan)
    sfx.pon(load('whoosh_suave'), t - 0.12, gain - 7, pan, pico=True)


def tecleo(sfx, t0, t1, gain=-10, pan=0.1, ritmo=7.5):
    t = t0
    while t < t1:
        sfx.pon(velocidad(load('tecla'), RNG.uniform(0.94, 1.08)), t, gain + RNG.uniform(-4, 0), pan + RNG.uniform(-0.12, 0.12), largo=0.42, sale=0.12)
        t += RNG.choice([1, 1, 1, 1.5, 2.4]) / ritmo * RNG.uniform(0.85, 1.15)


def ambiente(sfx, nombre, t0, t1, gain, pan=0.0, entra=0.4, sale=0.4, banda=None, tipo='low'):
    x = bucle(nombre, t1 - t0)
    if banda is not None:
        x = filtra(x, banda, tipo)
    sfx.pon(x, t0, gain + 6, pan, entra=entra, sale=sale)


def compone(musica, sfx):
    F = {k: SPAN[k][0] for k in SPAN}

    # I · biblioteca: sala, reloj, máquina de escribir y el libro que se abre
    a = F['s1']
    ambiente(sfx, 'sala', 0, 10.8, -14, entra=0.3, sale=0.6)
    ambiente(sfx, 'reloj', 0.1, 6.0, -23, -0.4, entra=0.4, sale=0.8)
    musica.pon(load('golpe_ancho'), 0.05, -17, largo=3.5, sale=2)
    musica.pon(colchon(['D3', 'A3'], 4.2, 0.9, 1.4, 0.12, 1), 0.0, 1)
    nota(musica, 'cuenco', 'D3', 0.05, -15)
    tema(musica, 0.35, 0.68, 'piano', -6)
    musica.pon(colchon(['Bb2', 'F3', 'D4'], 3.2, 0.9, 1.1, 0.2, 2), 3.35, 1)
    nota(musica, 'bajo', 'Bb1', 3.5, -9)
    tema(musica, 3.75, 0.55, 'piano', -9, [('F4', 1), ('A4', 1), ('G4', 1), ('D4', 1)])
    tecleo(sfx, 3.5, 5.75, -9)
    abre = 5.95 + 0.35
    sfx.pon(load('libro_abre'), abre, -6)
    sfx.pon(load('pagina'), abre + 0.35, -7, -0.15)
    sfx.pon(load('pagina_corta'), abre + 0.95, -10, 0.1)
    musica.pon(colchon(['F2', 'C3', 'A3'], 2.6, 0.8, 1.0, 0.35, 3), 6.0, 1)
    nota(musica, 'bajo', 'F2', 6.1, -9)
    brota = 5.95 + 1.55
    sfx.pon(load('aliento'), brota - 0.9, -17, largo=1.6, sale=0.2)
    sfx.pon(load('destellos'), brota, -21, entra=0.3, sale=1.4, largo=3.1)
    sfx.pon(load('whoosh_largo'), brota + 0.7, -16, pico=True)
    musica.pon(colchon(['C3', 'G3', 'E4'], 2.9, 0.7, 0.9, 0.45, 4), 8.2, 1)
    nota(musica, 'bajo', 'C2', 8.35, -9)
    arpa(musica, brota + 0.1, ['D4', 'F4', 'A4', 'C5', 'D5', 'F5', 'A5'], 0.36, -9)

    # II · siglo XIX: guitarra, violonchelo y una plaza a lo lejos
    a, b = SPAN['s2']
    hoja(sfx, a)
    sfx.pon(load('whoosh_grave'), a + 0.3, -17, pico=True)
    L = seccion(musica, a, b, ['Dm', 'Dm', 'F', 'F', 'C', 'C', 'Bb', 'Bb', 'Dm', 'Dm', 'A', 'A'], 'guitarra', (0, 0.5, 1, 1.5), 1, 0.25, semilla=10)
    percute(musica, a + 6 * L, L, 6, 1)
    canto(musica, a + 4 * L, [('C4', 1.5 * L), ('E4', 0.5 * L), ('D4', 1.5 * L), ('F4', 0.5 * L), ('A3', 2 * L)], -19, 0.15, 30)
    for k, t in enumerate((2.95, 4.43, 5.23)):
        sfx.pon(load('whoosh_suave'), a + t, -15, 0.35 - 0.35 * k, pico=True)
        sfx.pon(load('libro_pone'), a + t + 0.22, -13, 0.1)
    sfx.pon(load('whoosh_suave'), a + 6.4, -16, pico=True)
    for t, p in ((6.95, -0.2), (7.78, 0.3), (8.68, 0.0)):
        sfx.pon(load('hoja'), a + t - 0.1, -10, p)
        sfx.pon(load('libro_pone'), a + t + 0.28, -11, p)
    ambiente(sfx, 'voces', a + 9.6, b + 0.3, -20, 0.1, 0.4, 0.5, [250, 1700], 'band')
    sfx.pon(load('trote'), a + 9.85, -13, -0.35, entra=0.3, sale=0.6)
    nota(sfx, 'campana', 'G3', a + 9.9, -21, 0.3, largo=3.0, sale=1.5)

    # III · Porfiriato y Revolución: ciudad, locomotora y quiebre hacia el tambor
    a, b = SPAN['s3']
    q = 7.4  # entra la prensa de 1911
    hoja(sfx, a)
    ambiente(sfx, 'voces', a - 0.2, a + 7.3, -17, 0, 0.3, 0.5, [250, 2000], 'band')
    sfx.pon(velocidad(load('trote'), 0.95), a + 0.05, -11, -0.3, sale=0.5)
    sfx.pon(velocidad(load('timbre'), 0.55), a + 0.7, -23, 0.35, largo=1.6, sale=0.8)
    L = seccion(musica, a, a + q, ['F', 'F', 'C', 'C', 'Bb', 'Bb', 'F', 'C'], 'pizz', (0, 0.5, 1, 1.5), 2, 0.4, semilla=40)
    percute(musica, a, L, 8, 2)
    tema(musica, a + 2 * L, L / 2, 'piano', -10, [('E5', 1), ('G4', 1), ('C5', 2), ('D5', 1), ('F5', 1), ('Bb4', 2), ('C5', 2), ('G4', 2)])
    sfx.pon(load('hoja'), a + 3.0, -13, 0.3)
    sfx.pon(load('vapor'), a + 4.55, -8, 0.1, entra=0.3, sale=0.7, largo=2.1)
    sfx.pon(load('obturador'), a + 6.25, -12)
    for k, t in enumerate((7.72, 8.22, 8.78)):
        sfx.pon(load('whoosh_suave'), a + t - 0.22, -12, 0.3 - 0.3 * k, pico=True)
        sfx.pon(load('hoja'), a + t - 0.3, -11, 0.3 - 0.3 * k)
        musica.pon(load('timbal'), a + t, -14 + k, largo=1.8, sale=0.6)
    luz = 9.2
    musica.pon(colchon(['D3', 'A3', 'E3'], 2.2, 0.5, 0.6, 0.15, 60), a + q - 0.1, 2)
    sfx.pon(load('llamarada'), a + luz + 0.15, -9, pico=True)
    ambiente(sfx, 'fuego', a + luz, b + 0.2, -17, 0, 0.2, 0.6)
    for k, (t, p) in enumerate(((9.62, -0.5), (10.05, 0.4), (10.62, 0.0))):
        sfx.pon(filtra(load('disparo'), 2600, 'low'), a + t, -17 - 1.5 * k, p, largo=1.4, sale=0.8)
    sfx.pon(load('trote'), a + 10.85, -12, 0.3, sale=0.5)
    ambiente(sfx, 'multitud', a + 12.0, b + 0.1, -22, 0, 0.5, 0.5, 1900)
    L = seccion(musica, a + luz, b, ['Dm', 'Dm', 'Bb', 'Bb', 'A', 'A'], 'piano', (0, 0.75, 1, 1.75), 0, 0.2, semilla=62)
    percute(musica, a + luz, L, 6, 3)
    musica.pon(load('bombo'), a + luz, -9, largo=3, sale=1.5)
    musica.pon(load('bronce'), a + luz, -21, sale=0.8)
    canto(musica, a + luz, [('D3', 2 * L), ('F3', 1.5 * L), ('E3', 0.5 * L), ('C#4', 1.0 * L), ('A3', 1.0 * L)], -13, -0.15, 70)

    # IV · exilio y universidad: lápiz, mar y piano que se abre
    a, b = SPAN['s4']
    hoja(sfx, a)
    ambiente(sfx, 'sala', a, b, -17)
    for t in (0.25, 1.6):
        sfx.pon(load('lapiz'), a + t, -13, 0.2, entra=0.05, sale=0.3, largo=1.3)
    L = seccion(musica, a, b, ['Bb', 'Bb', 'F', 'F', 'Gm', 'Gm', 'Bb', 'Bb', 'F', 'C'], 'piano', (0, 0.5, 1, 1.5), 1, 0.4, semilla=90)
    ambiente(sfx, 'olas', a + 2.75, a + 6.2, -11, 0, 0.5, 0.6)
    sfx.pon(filtra(load('sirena'), 1600, 'low'), a + 3.05, -17, 0.35, entra=0.1, sale=1.2, largo=2.7)
    canto(musica, a + 2 * L, [('F4', 1.0 * L), ('A4', 0.5 * L), ('G4', 0.5 * L), ('D4', 1.5 * L), ('Bb3', 0.5 * L)], -17, 0.1, 100)
    arpa(musica, a + 3.0, ['A3', 'D4', 'F4', 'A4', 'C5', 'D5'], 0.3, -12)
    sfx.pon(load('hoja'), a + 3.9, -13, 0.3)
    for t, p in ((5.95, -0.35), (6.15, 0.35)):
        sfx.pon(load('carton'), a + t, -8, p)
    sfx.pon(load('sello'), a + 6.6, -13, 0.1)
    for t in (6.98, 7.48, 8.5, 9.62):
        sfx.pon(load('obturador'), a + t, -13)
    percute(musica, a + 6 * L, L, 4, 1)

    # V · 1968: ostinato grave, voces, papeles y taller
    a, b = SPAN['s5']
    hoja(sfx, a)
    ambiente(sfx, 'multitud', a - 0.3, a + 5.0, -18, 0, 0.6, 1.0, 1700)
    ambiente(sfx, 'voces', a - 0.3, a + 10.0, -16, 0.1, 0.6, 0.8, [200, 2200], 'band')
    pod, est, tra = palabra('s5', 'poder'), palabra('s5', 'Estado'), palabra('s5', 'trabajadores')
    L = seccion(musica, a, pod - 0.02, ['Dm', 'Dm', 'Dm', 'Bb', 'Bb', 'Gm', 'A', 'A'], 'pizz', (0, 0.25, 0.75, 1, 1.5), 1, 0.12, -6, semilla=120)
    percute(musica, a, L, 8, 2)
    canto(musica, a + 2 * L, [('D4', 1 * L), ('F4', 1 * L), ('E4', 1 * L), ('D4', 1 * L), ('A3', 2 * L)], -17, -0.1, 130)
    for t in (2.35, 4.72):
        sfx.pon(load('obturador'), a + t, -9)
    for k in range(4):
        sfx.pon(load('hoja'), a + 4.9 + k * 0.55, -13 - k, 0.4 - 0.27 * k)
    for t, g in ((pod - 0.12, -7), (est - 0.1, -6)):
        musica.pon(load('timbal'), t, g, pico=True)
        musica.pon(load('bombo'), t, g - 5, pico=True, largo=2.2, sale=1.2)
        sfx.pon(load('obturador'), t, -10)
    L = seccion(musica, pod - 0.02, b, ['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb'], 'marimba', (0, 0.5, 1, 1.5), 1, 0.3, semilla=140)
    percute(musica, pod, L, 6, 3)
    ambiente(sfx, 'taller', tra - 0.15, a + 12.55, -15, 0, 0.25, 0.5, 5200)
    ambiente(sfx, 'viento', a + 12.25, b + 0.3, -17, 0, 0.4, 0.5)
    for t in (11.1, 12.4):
        sfx.pon(load('obturador'), a + t, -12)

    # VI · ciencias sociales: cada disciplina enciende un nodo
    a, b = SPAN['s6']
    hoja(sfx, a)
    L = seccion(musica, a, b, ['F', 'F', 'C', 'C', 'Dm', 'Dm', 'Bb', 'Bb', 'F', 'C'], 'marimba', (0, 0.5, 1, 1.5), 1, 0.45, semilla=160)
    percute(musica, a, L, 10, 2)
    sfx.pon(load('whoosh_largo'), a + 0.5, -17, pico=True)
    for k, (w, n) in enumerate((('antropología', 'D4'), ('sociología', 'F4'), ('economía', 'A4'), ('ciencia', 'C5'))):
        t = palabra('s6', w)
        nota(musica, 'vibra', n, t, -9, [-0.4, 0.4, 0.4, -0.4][k])
        sfx.pon(load('tic'), t, -12, [-0.4, 0.4, 0.4, -0.4][k])
        sfx.pon(load('whoosh_suave'), t - 0.1, -20, pico=True)
    for t, p in ((6.3, 0.3), (6.5, -0.3), (9.7, 0.3), (10.0, -0.3)):
        sfx.pon(load('hoja'), a + t - 0.1, -10, p)
    sfx.pon(load('obturador'), a + 7.66, -12)
    sfx.pon(load('lapiz'), a + 7.8, -9, 0.1, largo=1.35, sale=0.25)
    sfx.pon(load('sello'), a + 9.08, -13, 0.25)
    sfx.pon(load('cajon'), a + 9.5, -17, -0.2)
    canto(musica, a + 6 * L, [('D4', 1 * L), ('F4', 1 * L), ('A4', 1 * L), ('G4', 1 * L)], -18, 0.1, 180)

    # VII · la misma plaza en tres épocas, galería, marca y créditos
    a, b = SPAN['s7']
    hoja(sfx, a)
    ambiente(sfx, 'voces', a - 0.2, a + 2.2, -22, 0, 0.3, 0.6, [250, 1700], 'band')
    sfx.pon(load('trote'), a - 0.1, -13, -0.3, sale=0.6)
    sfx.pon(load('vapor'), a + 1.75, -17, 0.2, entra=0.4, sale=0.6, largo=2.2)
    sfx.pon(velocidad(load('timbre'), 0.55), a + 2.2, -25, 0.3, largo=1.5, sale=0.8)
    ambiente(sfx, 'ciudad', a + 3.5, a + 6.0, -15, 0, 0.6, 0.7)
    for t in (1.75, 3.55):
        sfx.pon(load('whoosh_suave'), a + t + 0.35, -13, pico=True)
    L = seccion(musica, a, a + 9.7, ['Dm', 'Dm', 'Bb', 'Bb', 'F', 'F', 'C', 'C', 'Gm', 'A'], 'piano', (0, 0.5, 1, 1.5), 1, 0.45, semilla=200)
    percute(musica, a + 4 * L, L, 5, 1)
    canto(musica, a + 2 * L, [('D4', 1 * L), ('F4', 1 * L), ('A4', 1.5 * L), ('G4', 0.5 * L), ('E4', 1 * L), ('G4', 1 * L), ('Bb4', 1 * L), ('A4', 0.9 * L)], -15, 0.1, 210)
    sfx.pon(load('whoosh_grave'), a + 6.2, -15, pico=True)
    sfx.pon(load('whoosh_largo'), a + 8.6, -14, pico=True)
    sfx.pon(load('libro_cierra'), a + 9.62, -4)
    m = a + 9.75
    musica.pon(load('golpe_ancho'), m, -13, pico=True, sale=1.5)
    nota(musica, 'bajo', 'D2', m, -5)
    nota(musica, 'cuenco', 'D3', m, -11)
    musica.pon(colchon(['D3', 'A3', 'F#4', 'A4'], 4.2, 0.5, 1.4, 0.5, 220), m - 0.1, 3)
    arpa(musica, m + 0.05, ['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'], 0.13, -8)
    tema(musica, m + 1.15, 0.62, 'piano', -6, [('D5', 1), ('F#5', 1), ('E5', 1), ('A4', 1.6)])
    # créditos
    c = a + 13.0
    sfx.pon(load('hoja'), c + 0.1, -13)
    for k, (base, grave) in enumerate(((['Bb2', 'F3', 'D4'], 'Bb1'), (['F2', 'C3', 'A3'], 'F2'), (['D3', 'A3', 'F#4'], 'D2'))):
        t = c + k * 1.55
        musica.pon(colchon(base, 1.55 + 1.3 if k < 2 else 2.4, 0.6, 1.1, 0.35, 230 + k), t - 0.2, 1)
        nota(musica, 'bajo', grave, t, -10)
    tema(musica, c + 0.05, 0.52, 'piano', -9, [('D5', 1), ('C5', 1), ('Bb4', 1), ('A4', 1), ('C5', 1), ('G4', 1), ('F#4', 1), ('A4', 1), ('D5', 1)])


# ---------------------------------------------------------------- mezcla
def seseo(x, corte=4800, techo=0.045, minimo=0.3):
    """atenúa las eses: separa la banda alta y la baja de nivel solo cuando sobresale"""
    sos = signal.butter(2, corte, btype='low', fs=SR, output='sos')
    grave = signal.sosfiltfilt(sos, x).astype(np.float32)
    alta = x - grave
    env = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, 45, fs=SR, output='sos'), alta ** 2), 1e-12))
    g = np.clip((techo / np.maximum(env, techo)) ** 0.8, minimo, 1.0)
    return (grave + 0.8 * alta * g).astype(np.float32)


def voz():
    v = Bus()
    for n in TL['narration']:
        ruta = ROOT / 'audio-src' / 'narracion' / f"{n['id']}.mp3"
        crudo = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ruta), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        x = filtra(np.frombuffer(crudo, dtype=np.float32), 75, 'high')
        # un poco de cuerpo en graves medios y menos dureza en 6 kHz
        x = seseo(x + 0.12 * filtra(x, [150, 320]) + 0.22 * filtra(x, [1800, 3800]))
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
