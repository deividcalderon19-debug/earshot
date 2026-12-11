"""Mezcla de audio del reel: narración, partitura original y efectos, sincronizados con la línea de tiempo.

Lee src/data/timeline.json y src/data/cues.json (los mismos tiempos que usan las escenas) y la biblioteca de
audio-src/lib (tools/sonidos.py). Escribe:
  public/audio/mezcla.flac       mezcla final normalizada (-14 LUFS integrados, picos por debajo de -1 dBTP)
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
TOTAL = TL['totalSeconds'] + 0.4
N = int(TOTAL * SR)
RNG = np.random.default_rng(38)


def cue(scene, key):
    return SPAN[scene][0] + CUES[scene][key]


def word(scene, text, nth=0):
    ws = [w for w in TL['words'] if w['scene'] == scene and w['text'].strip('.,;:') == text]
    return ws[nth]['t0']


def db(x):
    return 10 ** (x / 20)


_cache = {}


def load(name):
    if name not in _cache:
        x, sr = sf.read(LIB / f'{name}.wav', dtype='float32', always_2d=False)
        if x.ndim > 1:
            x = x.mean(axis=1)
        assert sr == SR, name
        _cache[name] = x
    return _cache[name]


def resample(x, rate):
    """cambio de velocidad (y altura) por interpolación lineal"""
    n = int(len(x) / rate)
    return np.interp(np.arange(n) * rate, np.arange(len(x)), x).astype(np.float32)


class Bus:
    def __init__(self):
        self.x = np.zeros((N, 2), dtype=np.float32)

    def add(self, sig, t, gain=0.0, pan=0.0, fade_in=0.0, fade_out=0.0, length=None):
        sig = np.asarray(sig, dtype=np.float32)
        if length is not None:
            sig = sig[: int(length * SR)]
        if sig.ndim == 1:
            a = (pan + 1) * np.pi / 4
            sig = np.stack([sig * np.cos(a), sig * np.sin(a)], axis=1) * np.sqrt(2)
        sig = sig.copy() * db(gain)
        if fade_in:
            k = min(len(sig), int(fade_in * SR))
            sig[:k] *= np.linspace(0, 1, k)[:, None] ** 2
        if fade_out:
            k = min(len(sig), int(fade_out * SR))
            sig[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
        i = int(round(t * SR))
        if i < 0:
            sig = sig[-i:]
            i = 0
        j = min(N, i + len(sig))
        if j > i:
            self.x[i:j] += sig[: j - i]


def loop(name, dur):
    x = load(name)
    reps = int(np.ceil(dur * SR / len(x))) + 1
    return np.tile(x, reps)[: int(dur * SR)]


# ---------------------------------------------------------------- síntesis
def pad(freqs, dur, attack=1.2, release=1.6, bright=0.5, seed=0):
    """colchón de cuerdas suaves: parciales con desafinación lenta, estéreo"""
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros((len(t), 2), dtype=np.float64)
    for f in freqs:
        for ch, det in ((0, -0.0025), (1, 0.0025)):
            for v in (-1, 0, 1):
                ff = f * (1 + det * v + 0.0008 * r.standard_normal())
                lfo = 1 + 0.002 * np.sin(2 * np.pi * (0.13 + 0.05 * r.random()) * t + r.random() * 6)
                for h in range(1, 7):
                    amp = (1 / h) * np.exp(-(h - 1) * (1.2 - bright))
                    out[:, ch] += amp * np.sin(2 * np.pi * ff * h * t * lfo + r.random() * 6.28)
    env = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / release).clip(0, 1)
    env = env ** 1.5 * (1 + 0.06 * np.sin(2 * np.pi * 0.21 * t))
    out *= env[:, None]
    b, a = signal.butter(2, 1800 + bright * 2400, fs=SR)
    out = signal.lfilter(b, a, out, axis=0)
    return (out / (len(freqs) * 9)).astype(np.float32)


def flute(freq, dur, seed=0):
    """flauta de aire: fundamental con vibrato tardío, armónicos débiles y soplo filtrado"""
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.35) / 0.5, 0, 1)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph + 0.4) + 0.07 * np.sin(3 * ph + 1.1)
    noise = r.standard_normal(len(t))
    b, a = signal.butter(2, [freq * 0.8, freq * 3.2], btype='band', fs=SR)
    breath = signal.lfilter(b, a, noise) * 0.35
    env = np.clip(t / 0.14, 0, 1) * np.clip((dur - t) / 0.35, 0, 1)
    env *= 1 + 0.08 * np.sin(2 * np.pi * 0.7 * t)
    chiff = np.exp(-t / 0.05) * 0.4 * noise
    return ((tone * 0.55 + breath) * env + chiff * np.clip(t / 0.01, 0, 1) * 0.3).astype(np.float32) * 0.5


def tick(freq, decay=0.03, noise=0.5, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(decay * 6 * SR)) / SR
    x = np.sin(2 * np.pi * freq * t) * np.exp(-t / decay) + noise * r.standard_normal(len(t)) * np.exp(-t / (decay * 0.3))
    b, a = signal.butter(2, [800, 9000], btype='band', fs=SR)
    return (signal.lfilter(b, a, x) * 0.5).astype(np.float32)


def reverb_ir(sec=2.6, seed=1):
    r = np.random.default_rng(seed)
    t = np.arange(int(sec * SR)) / SR
    ir = r.standard_normal((len(t), 2)) * np.exp(-t / (sec / 6.9))[:, None]
    b, a = signal.butter(1, 5200, fs=SR)
    ir = signal.lfilter(b, a, ir, axis=0)
    ir[: int(0.012 * SR)] = 0
    return (ir / np.sqrt((ir ** 2).sum(axis=0))).astype(np.float32)


HZ = {}
for i, n in enumerate(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']):
    for o in range(0, 7):
        HZ[f'{n}{o}'] = 440 * 2 ** ((i - 9) / 12 + (o - 4))
HZ.update({k.replace('Eb', 'D#'): v for k, v in HZ.items() if 'Eb' in k})


def nota(inst, n):
    return load(f'{inst}_{n.replace("#", "s")}')


CHORDS = {
    'Dm': (['D3', 'F3', 'A3'], 'D2', ['D4', 'F4', 'A4', 'D5', 'F5', 'A5']),
    'Bb': (['Bb2', 'D3', 'F3'], 'Bb1', ['Bb4', 'D4', 'F4', 'D5', 'F5', 'Bb4']),
    'F': (['F3', 'A3', 'C4'], 'F2', ['F4', 'A4', 'C5', 'F5', 'A5', 'C5']),
    'C': (['C3', 'E3', 'G3'], 'C2', ['E4', 'G4', 'C5', 'E5', 'G4', 'C5']),
    'Gm': (['G2', 'Bb2', 'D3'], 'G2', ['G4', 'Bb4', 'D5', 'G4', 'D5', 'Bb4']),
    'A': (['A2', 'D3', 'E3'], 'A2', ['A4', 'D5', 'E5', 'A4', 'E4', 'D5']),
    'D': (['D3', 'F#3', 'A3'], 'D2', ['D4', 'A4', 'D5', 'F#5', 'A5', 'D5']),
}


def harp_note(n):
    avail = {'D4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'E5', 'F5', 'F#5', 'G5', 'A5'}
    return n if n in avail else None


def marimba_note(n):
    avail = {'D4', 'E4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'E5', 'F5', 'A5'}
    return n if n in avail else None


# ---------------------------------------------------------------- composición
def compose(music, sfx):
    # I · el origen: dron oscuro, cuenco y viento
    a, b = SPAN['s1']
    music.add(pad([HZ['D2'], HZ['A2']], b - a + 1.5, attack=3.0, release=2.0, bright=0.1, seed=1), a + 0.1, gain=2)
    music.add(load('bowl_A3'), cue('s1', 'luz'), gain=-12)
    sfx.add(loop('viento', b - a + 1.0), a + 1.2, gain=-14, fade_in=3.0, fade_out=1.5)
    sfx.add(load('aliento'), cue('s1', 'granoToca') - 1.45, gain=-16)
    land = cue('s1', 'granoToca')
    sfx.add(load('golpe_suave'), land, gain=-4)
    sfx.add(resample(load('manzana_cae'), 1.6), land, gain=-12)
    sfx.add(tick(2400, 0.02, 0.8, seed=3), land + 0.18, gain=-20, pan=0.1)
    sfx.add(tick(2100, 0.015, 0.8, seed=4), land + 0.31, gain=-26, pan=0.1)
    sfx.add(load('whoosh_largo'), cue('s1', 'paisaje') - 0.6, gain=-16)
    music.add(load('bowl_D4'), cue('s1', 'titulo'), gain=-9)
    for k, n in enumerate(['D4', 'F4', 'A4', 'D5', 'F5', 'A5']):
        music.add(nota('harp', n), cue('s1', 'titulo') + 0.1 + k * 0.11, gain=-13 - k, pan=-0.3 + k * 0.12)

    # II-IV · desarrollo: progresión, marimba, bajo y percusión que crecen escena a escena
    sections = [
        ('s2', ['Dm', 'Bb', 'F', 'C'], 1),
        ('s3', ['Gm', 'Dm', 'Bb', 'C'], 2),
        ('s4', ['Dm', 'F', 'C', 'Dm'], 2),
    ]
    for sid, prog_, level in sections:
        a, b = SPAN[sid]
        L = (b - a) / len(prog_)
        beat = L / 4
        for ci, ch in enumerate(prog_):
            t0 = a + ci * L
            notes, bass, arp = CHORDS[ch]
            music.add(pad([HZ[n] for n in notes], L + 1.4, attack=0.9, release=1.3, bright=0.35 + 0.1 * level, seed=ci + 10 * level), t0 - 0.3, gain=-1)
            music.add(nota('bass', bass), t0, gain=-7)
            pattern = [0, 1.5, 2, 3] if level == 1 else [0, 0.5, 1.5, 2, 2.5, 3, 3.5]
            for k, pos in enumerate(pattern):
                n = marimba_note(arp[k % len(arp)])
                if n:
                    music.add(nota('marimba', n), t0 + pos * beat, gain=-15 + (3 if pos == 0 else 0), pan=0.35 * np.sin(k * 1.7))
            if level >= 2:
                for k in range(8):
                    music.add(load('shaker'), t0 + k * beat / 2, gain=-23 + (3 if k % 2 else 0), pan=0.4)
                music.add(load('tom'), t0, gain=-14)
                music.add(load('tom'), t0 + 2 * beat, gain=-18)
            if sid == 's4':
                music.add(load('bloque'), t0 + 1.5 * beat, gain=-22, pan=-0.3)
                music.add(load('bloque'), t0 + 3.5 * beat, gain=-24, pan=-0.3)

    # transiciones y movimientos de cámara
    sfx.add(load('papel'), SPAN['s2'][0] - 0.8, gain=-8)
    sfx.add(load('whoosh_grave'), cue('s2', 'zoom') - 0.2, gain=-15)
    sfx.add(load('whoosh_suave'), cue('s2', 'rio') + 0.3, gain=-18, pan=-0.2)
    for k in range(2):
        sfx.add(tick(1500, 0.03, 0.3, seed=10 + k), cue('s2', 'sitios') + 0.2 + k * 0.6, gain=-20, pan=0.4)
    sfx.add(load('swoosh'), cue('s2', 'teocintle') - 0.9, gain=-14)
    sfx.add(load('swoosh'), cue('s2', 'morfo') - 0.9, gain=-15)
    sfx.add(load('aliento'), cue('s2', 'morfoFin') - 1.5, gain=-16)
    sfx.add(load('papel_rasgado'), SPAN['s3'][0] - 0.8, gain=-9)
    sfx.add(loop('campo', 14.5), SPAN['s3'][0] - 0.6, gain=-20, fade_in=1.5, fade_out=2.0)
    sfx.add(loop('viento_hojas', 14.5), SPAN['s3'][0] - 0.6, gain=-24, fade_in=1.5, fade_out=2.0)
    sfx.add(load('whoosh_largo'), cue('s3', 'sedentarismo') - 1.4, gain=-17)
    sfx.add(load('whoosh_largo'), cue('s3', 'urbanizacion') - 1.3, gain=-17)
    sfx.add(load('papel'), cue('s3', 'urbanizacion') + 0.9, gain=-12, pan=0.3)

    # IV · milpa → nixtamal → cocina
    sfx.add(load('papel'), SPAN['s4'][0] - 0.8, gain=-8)
    sfx.add(loop('viento_hojas', 5.0), SPAN['s4'][0], gain=-22, fade_in=1.0, fade_out=1.0)
    sfx.add(load('whoosh_grave'), cue('s4', 'olla') - 0.3, gain=-14)
    g0 = cue('s4', 'granos')
    for k in range(26):
        tt = g0 + 1.4 + k * 0.022 + RNG.random() * 0.16
        sfx.add(tick(2600 + RNG.random() * 2400, 0.012, 0.6, seed=100 + k), tt, gain=-24 + RNG.random() * 4, pan=RNG.uniform(-0.3, 0.3))
    for k in range(9):
        tt = g0 + 1.5 + k * 0.05 + RNG.random() * 0.12
        sfx.add(resample(load('gota'), RNG.uniform(0.85, 1.5)), tt, gain=-17 - RNG.random() * 5, pan=RNG.uniform(-0.2, 0.2))
    sfx.add(load('hervor'), cue('s4', 'nixtamal') + 0.2, gain=-19, fade_in=0.8, fade_out=1.5, length=2.6)
    sfx.add(loop('fuego', 3.0), cue('s4', 'olla') + 0.6, gain=-14, fade_in=0.6, fade_out=1.0)
    sfx.add(load('whoosh_grave'), cue('s4', 'metate') - 0.7, gain=-15)
    m0 = cue('s4', 'metate') + 0.5
    rub = load('frotar')
    b_, a_ = signal.butter(2, [250, 3200], btype='band', fs=SR)
    rub = signal.lfilter(b_, a_, rub).astype(np.float32)
    for k in range(3):
        sfx.add(rub[: int(0.85 * SR)], m0 + k * 0.95, gain=-8, fade_in=0.08, fade_out=0.25, pan=-0.15)
        sfx.add(resample(load('grava'), 0.7), m0 + k * 0.95 + 0.05, gain=-18, pan=-0.15)
    sfx.add(loop('fuego', 2.6), cue('s4', 'comal'), gain=-16, fade_in=0.4, fade_out=1.0)

    # V · cosmovisión: la música se recoge; evidencia y relato con texturas distintas
    a, b = SPAN['s5']
    music.add(pad([HZ['D2'], HZ['A2'], HZ['D3']], b - a + 1.2, attack=1.4, release=1.6, bright=0.15, seed=51), a - 0.6, gain=0)
    sfx.add(load('whoosh_suave'), a - 0.9, gain=-12)
    music.add(load('bowl_A3'), cue('s5', 'evidencia') + 0.1, gain=-10)
    sfx.add(loop('grillos', b - a), a, gain=-30, fade_in=2.0, fade_out=2.0)
    music.add(load('bowl_D4'), cue('s5', 'relato'), gain=-11)
    sfx.add(load('aliento'), cue('s5', 'particulas') - 1.2, gain=-17)
    r = np.random.default_rng(5)
    for k in range(16):
        n = ['D5', 'E5', 'F5', 'A5', 'G5', 'C5'][k % 6]
        music.add(nota('harp', n), cue('s5', 'particulas') + k * 0.2 + r.random() * 0.1, gain=-22 - r.random() * 4, pan=r.uniform(-0.6, 0.6))
    mel = [('A4', 1.1), ('D5', 1.3), ('C5', 0.8), ('A4', 1.6)]
    tt = cue('s5', 'silueta') - 0.6
    for k, (n, d) in enumerate(mel):
        music.add(flute(HZ[n], d + 0.3, seed=k), tt, gain=-15, pan=0.1)
        tt += d
    music.add(nota('harp', 'A5'), word('s5', 'amarillo'), gain=-16, pan=-0.3)
    music.add(nota('harp', 'F#5'), word('s5', 'blanco'), gain=-17, pan=0.3)

    # VI · dioses: pulso ceremonial
    a, b = SPAN['s6']
    prog_ = ['Dm', 'C', 'Bb', 'A']
    L = (b - a) / 4
    sfx.add(load('swoosh'), a - 0.8, gain=-13)
    for ci, ch in enumerate(prog_):
        t0 = a + ci * L
        notes, bass, arp = CHORDS[ch]
        music.add(pad([HZ[n] for n in notes], L + 1.4, attack=0.7, release=1.2, bright=0.45, seed=60 + ci), t0 - 0.3, gain=-1)
        music.add(nota('bass', bass), t0, gain=-7)
        for k in range(4):
            music.add(load('tom'), t0 + k * L / 4, gain=-13 if k % 2 == 0 else -19)
            music.add(load('bombo'), t0 + k * L / 4, gain=-20)
        for k, pos in enumerate([0.5, 1.5, 2.5, 3.25]):
            n = marimba_note(arp[k % len(arp)])
            if n:
                music.add(nota('marimba', n), t0 + pos * L / 4, gain=-17, pan=0.3)
    for key in ('centeotl', 'chicomecoatl', 'xilonen'):
        sfx.add(load('papel'), cue('s6', key) - 0.35, gain=-9, pan={'centeotl': -0.4, 'chicomecoatl': 0, 'xilonen': 0.4}[key])
    tt = cue('s6', 'ciclo')
    for k, (n, d) in enumerate([('D5', 0.7), ('E5', 0.7), ('F5', 1.0), ('E5', 1.4)]):
        music.add(flute(HZ[n], d + 0.25, seed=20 + k), tt, gain=-17)
        tt += d

    # VII · patrimonio: plenitud
    a, b = SPAN['s7']
    prog_ = ['Bb', 'F', 'C', 'Dm']
    L = (b - a) / 4
    sfx.add(load('papel_rasgado'), a - 0.8, gain=-9)
    sfx.add(load('papel'), a + 1.2, gain=-11, pan=0.4)
    for ci, ch in enumerate(prog_):
        t0 = a + ci * L
        notes, bass, arp = CHORDS[ch]
        music.add(pad([HZ[n] for n in notes], L + 1.4, attack=0.8, release=1.2, bright=0.55, seed=70 + ci), t0 - 0.3, gain=0)
        music.add(nota('bass', bass), t0, gain=-6)
        for k in range(8):
            n = harp_note(arp[k % len(arp)])
            if n:
                music.add(nota('harp', n), t0 + k * L / 8, gain=-16 + (2 if k == 0 else 0), pan=-0.4 + 0.1 * k)
        for k in range(8):
            music.add(load('shaker'), t0 + k * L / 8, gain=-24 + (3 if k % 2 else 0), pan=0.4)
        music.add(load('tom'), t0, gain=-15)
    sfx.add(load('papel_rasgado'), cue('s7', 'catalogo') - 0.5, gain=-8)
    for i in range(5):
        sfx.add(load('bloque'), cue('s7', 'catalogo') + 0.4 + i * 0.28, gain=-17, pan=-0.6 + i * 0.3)
    music.add(load('bowl_D4'), cue('s7', 'diversidad'), gain=-15)

    # VIII · cierre: resolución en re mayor
    a, b = SPAN['s8']
    prog_ = [('Bb', 0.0), ('F', 2.2), ('Gm', 4.4), ('C', 6.2 - 0.0)]
    sfx.add(loop('viento_hojas', 7.5), a - 0.8, gain=-17, fade_in=1.5, fade_out=1.5)
    sfx.add(loop('viento', 7.0), a - 0.8, gain=-22, fade_in=1.5, fade_out=1.5)
    ends = [2.2, 4.4, 6.2, cue('s8', 'marca') - a]
    for (ch, st), en in zip(prog_, ends):
        notes, bass, arp = CHORDS[ch]
        music.add(pad([HZ[n] for n in notes], en - st + 1.4, attack=0.9, release=1.3, bright=0.5, seed=80 + int(st)), a + st - 0.3, gain=-1)
        music.add(nota('bass', bass), a + st, gain=-7)
        for k in range(4):
            n = harp_note(arp[k % len(arp)])
            if n:
                music.add(nota('harp', n), a + st + k * (en - st) / 4, gain=-18, pan=-0.3 + 0.2 * k)
    piano = [('A4', 0.6), ('D5', 1.4), ('C5', 0.7), ('A4', 0.9), ('Bb4', 1.2), ('A4', 0.9), ('G4', 0.8), ('F4', 1.5)]
    tt = a + 0.6
    for n, d in piano:
        music.add(nota('piano', n), tt, gain=-12)
        tt += d
    sfx.add(load('whoosh_grave'), cue('s8', 'mazorca') - 0.6, gain=-14)
    music.add(load('bowl_D4'), cue('s8', 'mazorca') + 0.1, gain=-9)
    music.add(pad([HZ[n] for n in ['D3', 'F#3', 'A3', 'D4']], b - cue('s8', 'marca') + 1.6, attack=1.0, release=2.4, bright=0.45, seed=90), cue('s8', 'marca') - 0.4, gain=0, fade_out=1.0)
    music.add(nota('bass', 'D2'), cue('s8', 'marca'), gain=-6)
    music.add(load('bowl_A3'), cue('s8', 'marca'), gain=-10)
    for k, n in enumerate(['D4', 'A4', 'D5', 'F#5', 'A5']):
        music.add(nota('harp', n), cue('s8', 'marca') + 0.15 + k * 0.14, gain=-13 - k * 0.8, pan=-0.4 + k * 0.2)
    for k, n in enumerate(['D4', 'F#4', 'A4', 'D5']):
        music.add(nota('piano', n), cue('s8', 'marca') + 1.4 + k * 0.02, gain=-15)


def voice_track():
    v = Bus()
    for n in TL['narration']:
        path = ROOT / 'audio-src' / 'narracion' / f"{n['id']}.mp3"
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, dtype=np.float32).copy()
        b, a = signal.butter(2, 75, btype='high', fs=SR)
        x = signal.lfilter(b, a, x).astype(np.float32)
        v.add(x, n['fileStart'], gain=0)
    return v


def envelope(x, att=0.04, rel=0.45):
    """seguidor de envolvente de la voz para el ducking"""
    mono = np.abs(x).mean(axis=1)
    hop = 480
    frames = np.sqrt(np.add.reduceat(mono ** 2, np.arange(0, len(mono), hop)) / hop)
    out = np.zeros_like(frames)
    ka = np.exp(-hop / (att * SR))
    kr = np.exp(-hop / (rel * SR))
    s = 0.0
    for i, f in enumerate(frames):
        k = ka if f > s else kr
        s = k * s + (1 - k) * f
        out[i] = s
    return np.repeat(out, hop)[: len(mono)]


def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary:'):]
    I = float(tail.split('I:')[1].split('LUFS')[0])
    tp = float(tail.split('Peak:')[1].split('dBFS')[0])
    return I, tp


def main():
    voice = voice_track()
    music, sfx = Bus(), Bus()
    compose(music, sfx)

    # reverberación de sala para música y una parte de los efectos
    ir = reverb_ir()
    wet = np.stack([signal.fftconvolve(music.x[:, c] + 0.35 * sfx.x[:, c], ir[:, c])[:N] for c in range(2)], axis=1)
    music.x = music.x * 0.8 + wet.astype(np.float32) * 0.42

    # ducking: la música baja ~9 dB mientras habla la narradora, los efectos ~4 dB
    env = envelope(voice.x)
    act = np.clip(env / (env.max() * 0.18), 0, 1)
    music.x *= (1 - act * (1 - db(-9)))[:, None]
    sfx.x *= (1 - act * (1 - db(-4)))[:, None]

    gains = {'narracion': 0.0, 'musica': -2.0, 'efectos': 2.0}
    stems = {'narracion': voice.x * db(gains['narracion']), 'musica': music.x * db(gains['musica']), 'efectos': sfx.x * db(gains['efectos'])}
    mix = sum(stems.values())
    # final suave: los últimos 0.4 s
    k = int(0.5 * SR)
    mix[-k:] *= np.linspace(1, 0, k)[:, None]

    tmp = ROOT / 'audio-src' / 'premezcla.wav'
    sf.write(tmp, mix, SR, subtype='FLOAT')
    I, tp = lufs(tmp)
    g = -14.0 - I
    out = ROOT / 'public' / 'audio' / 'mezcla.flac'
    out.parent.mkdir(parents=True, exist_ok=True)
    # ganancia a -14 LUFS y limitador de picos reales en -1.5 dBTP
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-af', f'volume={g:.2f}dB,alimiter=limit={db(-1.5):.4f}:attack=3:release=60:level=false', '-ar', str(SR), '-c:a', 'flac', '-sample_fmt', 's32', str(out)], check=True)
    I2, tp2 = lufs(out)
    stdir = ROOT / 'audio-src' / 'stems'
    stdir.mkdir(exist_ok=True)
    for name, x in stems.items():
        sf.write(stdir / f'{name}.flac', np.clip(x * db(g), -1, 1), SR, subtype='PCM_24')
    tmp.unlink()
    print(json.dumps({'premezcla_lufs': I, 'ganancia_db': round(g, 2), 'final_lufs': I2, 'final_true_peak_dbtp': tp2, 'duracion_s': round(len(mix) / SR, 3)}))


if __name__ == '__main__':
    main()
