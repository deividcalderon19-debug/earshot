"""Partitura original del reel. Un motivo de seis notas pasa por las épocas de la pieza: vibráfono y piano de sala,
orquesta para el traslado de 1964, bajo eléctrico y piano Rhodes en 1978, balada de los noventa, marimba y cuerdas para la
televisión cultural, instrumentos pequeños para la serie infantil, ambiente electrónico y cierre abierto.
No cita temas de telenovelas, programas ni noticieros, y los timbres de soplo, parche y madera son una evocación, no una
reconstrucción de música prehispánica.

La orquesta, el bajo y la batería se ejecutan con FluidSynth (MuseScore General, licencia MIT); lo demás se sintetiza aquí.
Escribe audio-src/musica/{orquesta,metales,teclas,bajo,bateria,antiguos,sintes}.wav     Uso: python tools/musica.py
"""
import json, re, subprocess
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy import signal

R = Path(__file__).resolve().parent.parent; D = R / "audio-src/musica"; D.mkdir(parents=True, exist_ok=True); SR = 48000
SF = next(p for p in ("/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "/usr/share/sounds/sf2/MuseScore_General_Full.sf2", "/usr/share/sounds/sf2/FluidR3_GM.sf2") if Path(p).exists())
TL = json.loads((R / "src/data/timeline.json").read_text()); ESC = {e["id"]: e for e in TL["escenas"]}; N = int((TL["duracion"] + 1) * SR); rng = np.random.default_rng(1964)
I = dict(piano=0, clave=6, vibra=11, marimba=12, campana=14, organo=16, organo_r=18, violin=40, chelo=42, contra=43, tremolo=44, pizz=45, arpa=46, timbal=47, cuerdas=48, coro=52, trompeta=56, trombon=57, corno=60, metales=61, oboe=68, fagot=70, clarinete=71, flauta=73, pad=89, kalimba=108, bajo=33, pua=34, limpia=27, rhodes=4, celesta=8, glock=9, nylon=24, cbajo=32, fantasia=88)
f0 = lambda n: 440 * 2 ** ((n - 69) / 12); db = lambda x: 10 ** (x / 20)


def dice(e, p, n=1):
    f = lambda s: re.sub(r"[^\w-]", "", s.lower()); return [w["s"] for w in ESC[e]["palabras"] if f(w["w"]) == f(p)][n - 1]


def filtra(x, f, tipo="low", o=2): return signal.sosfilt(signal.butter(o, f, btype=tipo, fs=SR, output="sos"), x, axis=0)


# ------------------------------------------------------------------ pistas MIDI
class Midi:
    def __init__(s): s.ev = {}
    def nota(s, ins, n, t, d, v, hum=.006):
        t = max(0, t + rng.normal(0, hum)); v = int(np.clip(v + rng.normal(0, 3), 8, 124)); s.ev.setdefault(ins, []).extend([(t, 1, "note_on", dict(note=int(n), velocity=v)), (t + max(d, .04), 0, "note_off", dict(note=int(n)))])
    def expr(s, ins, t0, t1, a, b): s.ev.setdefault(ins, []).extend((t0 + (t1 - t0) * k / 14, 0, "control_change", dict(control=11, value=int(np.clip(a + (b - a) * k / 14, 1, 127)))) for k in range(15))
    def guarda(s, f, pan, kit=0):
        can = {x: k + (k >= 9) for k, x in enumerate(sorted(x for x in s.ev if x != "bat"))}; assert len(can) <= 15, len(can); can |= {"bat": 9} if "bat" in s.ev else {}
        m = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000)); u = 0
        for x, c in can.items(): tr += [mido.Message("program_change", channel=c, program=kit if x == "bat" else I[x]), mido.Message("control_change", channel=c, control=10, value=pan.get(x, 64)), mido.Message("control_change", channel=c, control=7, value=100)]
        for t, _, tipo, kw, c in sorted(((*e, can[x]) for x in can for e in s.ev[x]), key=lambda e: (e[0], e[1])): k = int(round(t * 1000)); tr.append(mido.Message(tipo, channel=c, time=max(0, k - u), **kw)); u = max(u, k)
        m.save(f)


orq, tec, baj, bat = Midi(), Midi(), Midi(), Midi()


class Audio:
    def __init__(s): s.x = np.zeros((N, 2))
    def pon(s, y, t, g=0., pan=0.):
        i = int(round(t * SR)); y = np.asarray(y); a = (pan + 1) * np.pi / 4; y = np.stack([y * np.cos(a), y * np.sin(a)], 1) * 1.414 if y.ndim == 1 else y
        if i < 0: y, i = y[-i:], 0
        j = min(N, i + len(y)); s.x[i:j] += y[: j - i] * db(g)


ant, sin = Audio(), Audio()

# ------------------------------------------------------------------ aerófonos, parches y madera
_c = {}


def memo(f):
    def g(*a, **k):
        q = (f.__name__, a, tuple(k.items()))
        if q not in _c: _c[q] = f(*a, **k)
        return _c[q]
    return g


def soplo(n, d, tipo="ocarina", desde=None, sem=0):
    """Aerófono: fundamental casi pura, vibrato tardío y ruido de aire alrededor de la nota. `desde` hace un portamento breve."""
    r, L = np.random.default_rng(sem), int((d + .25) * SR); t = np.arange(L) / SR; h = {"ocarina": (1, .09, .04, .01), "flauta": (1, .34, .20, .09, .04), "caracol": (1, .72, .5, .34, .22, .14, .08)}[tipo]; f = f0(n) * np.ones(L)
    if desde is not None: f = f0(n) * 2 ** ((desde - n) / 12 * np.exp(-t / .035))
    f = f * (1 + (.0065 if tipo != "caracol" else .003) * np.sin(2 * np.pi * (4.9 if tipo != "caracol" else 3.6) * t + r.random() * 6) * np.clip((t - .28) / .5, 0, 1) - .02 * np.exp(-t / (.04 if tipo != "caracol" else .16))); fase = 2 * np.pi * np.cumsum(f) / SR
    y = sum(a * np.sin((k + 1) * fase + .5 * k) for k, a in enumerate(h)); q = f0(n); air = filtra(r.standard_normal(L), [q * .75, min(q * 3.2, 9000)], "band") * (.34 if tipo == "flauta" else .22 if tipo == "ocarina" else .10); chiff = filtra(r.standard_normal(L), [q * 1.5, min(q * 5, 14000)], "band") * np.exp(-t / .03) * .3
    env = np.clip(t / (.07 if tipo != "caracol" else .2), 0, 1) ** 1.3 * np.clip((d + .25 - t) / .28, 0, 1) ** 1.2 * (1 + .05 * np.sin(2 * np.pi * 5.2 * t)); return (y / sum(h) * .75 + air + chiff) * env * .5


@memo
def huehuetl(f=74., dur=1.3, k=0):
    """Parche grave: modos de membrana circular con caída de tono y golpe de mano."""
    r = np.random.default_rng(7 + k); t = np.arange(int(dur * SR)) / SR; y = np.zeros(len(t))
    for m, a, c in ((1, 1, .42), (1.594, .55, .20), (2.136, .34, .13), (2.296, .26, .11), (2.653, .2, .09), (2.918, .14, .07)): y += a * np.sin(2 * np.pi * f * m * np.cumsum(1 + .09 * np.exp(-t / .03)) / SR + r.random()) * np.exp(-t / c)
    return (y * .5 + filtra(r.standard_normal(len(t)), [300, 2600], "band") * np.exp(-t / .012) * .5) * np.clip(t / .0015, 0, 1)


@memo
def lengueta(n, dur=.6, k=0):
    """Tambor de lengüetas: barra de madera sobre caja; dos modos y golpe de baqueta con hule."""
    r = np.random.default_rng(31 + k); t = np.arange(int(dur * SR)) / SR; f = f0(n); y = np.sin(2 * np.pi * f * t) * np.exp(-t / .16) + .34 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t / .045) + .16 * np.sin(2 * np.pi * f * 5.2 * t) * np.exp(-t / .02) + .4 * np.sin(2 * np.pi * 182 * t) * np.exp(-t / .05)
    return (y * .6 + filtra(r.standard_normal(len(t)), [500, 3800], "band") * np.exp(-t / .006) * .4) * np.clip(t / .001, 0, 1)


@memo
def cascabel(k=0, dur=.5):
    r = np.random.default_rng(90 + k); t = np.arange(int(dur * SR)) / SR; y = np.zeros(len(t))
    for _ in range(26):
        q = r.exponential(.07); i = int(q * SR)
        if i < len(t) - 10: u = t[: len(t) - i]; y[i:] += r.uniform(.3, 1) * np.exp(-q / .1) * sum(np.sin(2 * np.pi * f * u + r.random() * 6) * np.exp(-u / .05) for f in r.uniform(3400, 8200, 3))
    return y * .05


@memo
def semillas(k=0, dur=.12): r = np.random.default_rng(50 + k); t = np.arange(int(dur * SR)) / SR; return filtra(r.standard_normal(len(t)), [3800, 11000], "band") * np.clip(t / .018, 0, 1) * np.exp(-t / .028) * .5


# ------------------------------------------------------------------ sintetizadores
@memo
def sierra(n, d, brillo=9., cae=.25, arm=26, des=.004):
    """Diente de sierra aditiva; el filtro se cierra con el tiempo (los armónicos altos decaen antes)."""
    t = np.arange(int((d + .06) * SR)) / SR; y = np.zeros((len(t), 2))
    for c in (0, 1):
        for s in (-1, 1):
            f = f0(n) * (1 + s * des * (1 if c else .8))
            for h in range(1, arm + 1):
                if f * h > 15000: break
                y[:, c] += np.sin(2 * np.pi * f * h * t + h * .7 * c) / h * np.exp(-np.maximum(h - 1, 0) / brillo * (1 + t / cae * 2.2))
    return y * (np.clip(t / .004, 0, 1) * np.clip((d + .06 - t) / .06, 0, 1))[:, None] * .22


def almohada(ns, d, ataque=1.2, cae=1.4, brillo=5., sem=0):
    r, t = np.random.default_rng(sem), np.arange(int(d * SR)) / SR; y = np.zeros((len(t), 2)); ab = 1 + .55 * np.sin(2 * np.pi * .11 * t + sem)
    for n in ns:
        for c in (0, 1):
            for s in (-1, 0, 1):
                f = f0(n) * (1 + .0035 * s + .0006 * r.standard_normal()); p = r.random() * 6
                for h in range(1, 13):
                    if f * h < 9000: y[:, c] += np.sin(2 * np.pi * f * h * t + p * h + r.random() * 6) / h * np.exp(-(h - 1) / (brillo * ab))
    return y * (np.clip(t / ataque, 0, 1) * np.clip((d - t) / cae, 0, 1))[:, None] ** 1.3 / (len(ns) * 5)


@memo
def bombo_e(): t = np.arange(int(.42 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(46 + 120 * np.exp(-t / .022)) / SR) * np.exp(-t / .16) * np.clip(t / .001, 0, 1) + .25 * np.exp(-t / .003) * np.sin(2 * np.pi * 2600 * t)


@memo
def palma_e(k=0): r = np.random.default_rng(k + 3); t = np.arange(int(.3 * SR)) / SR; e = sum(np.where(t > q, np.exp(-(t - q) / c), 0) for q, c in ((0, .006), (.011, .006), (.022, .07))); return filtra(r.standard_normal(len(t)), [900, 5200], "band") * e * .6


@memo
def plato_e(k=0, d=.05): r = np.random.default_rng(k + 13); t = np.arange(int(d * 5 * SR)) / SR; return filtra(r.standard_normal(len(t)), 7500, "high") * np.exp(-t / d) * .35


def eco(x, t, fb=.42, n=5, corte=3200):
    """Eco alternado izquierda-derecha."""
    y = x.copy(); z = x.mean(1, keepdims=True) * np.array([[1., .2]]); i = int(t * SR)
    for k in range(1, n + 1): z = filtra(z, corte, o=1)[:, ::-1]; q = np.zeros_like(x); q[i * k:] = z[: len(x) - i * k]; y += q * fb ** k
    return y


def eco(x, t, fb=.42, n=5, corte=3200):
    """Eco alternado izquierda-derecha."""
    y = x.copy(); z = x.mean(1, keepdims=True) * np.array([[1., .2]]); i = int(t * SR)
    for k in range(1, n + 1): z = filtra(z, corte, o=1)[:, ::-1]; q = np.zeros_like(x); q[i * k:] = z[: len(x) - i * k]; y += q * fb ** k
    return y


# ------------------------------------------------------------------ ayudas de composición
class Comp:
    """Compás regular entre t0 y t1."""
    def __init__(s, t0, t1, n, k=4): s.t0, s.n, s.k = t0, n, k; s.L = (t1 - t0) / n; s.b = s.L / k
    def __call__(s, c, q=0.): return s.t0 + c * s.L + q * s.b


BOMBO, CAJA, ARO, HH, HHO, RIDE, CRASH, CRASH2, ESCO, SHK = 36, 38, 37, 42, 46, 51, 49, 57, 40, 82
ini = {k: e["ini"] for k, e in ESC.items()}; fin = {k: e["fin"] for k, e in ESC.items()}
# motivo: seis notas sobre re menor (la re mi fa mi do), en tiempos
MOT = [(69, 1), (74, 1), (76, .5), (77, 1.5), (76, 1), (72, 1), (74, 2)]
RES = [(77, 1), (76, .5), (74, .5), (72, 1), (69, 1), (70, 1.5), (72, .5), (69, 2)]
LAR = [(69, 2), (74, 3), (76, 1), (77, 2), (76, 1), (72, 1), (74, 4), (70, 2), (72, 1), (74, 1), (69, 4), (67, 2), (69, 1), (72, 1), (74, 6)]
DM, BB, CC, FA, GM, AM, A7 = (50, 57, 65, 69), (46, 53, 62, 69), (48, 55, 64, 67), (53, 57, 60, 69), (43, 55, 62, 70), (45, 57, 60, 64), (45, 55, 61, 64)


def frase(ns, t, b, f, tr=0, hasta=1e9):
    pre = None
    for n, d in ns:
        if t >= hasta - .05: break
        if n: f(n + tr, t, min(d * b, hasta - t), pre); pre = n + tr
        t += d * b


def acorde(m, ins, ns, t, d, v, e=(70, 108)):
    for n in ns: m.nota(ins, n, t - .03, d + .06, v)
    m.expr(ins, t, t + d * .5, *e); m.expr(ins, t + d * .52, t + d, e[1], e[0])


def arp(m, ins, ch, c, i, pat, v, div=2, largo=1.6, tr=12):
    for q, s in enumerate(pat): s is not None and m.nota(ins, ch[s % len(ch)] + tr + 12 * (s // len(ch)), c(i, q / div), c.b / div * largo, v + (8 if q % (2 * div) == 0 else 0))


oc = lambda g=-9, pan=.15, tipo="ocarina": (lambda n, t, d, p: ant.pon(soplo(n, d * .96, tipo, p, int(t * 100)), t, g, pan))
pe = lambda c, i, qs, g=-9: [ant.pon(huehuetl(74 if k == 0 else 98, k=k), c(i, q) + rng.normal(0, .004), g) for q, k in qs]


def s1():
    c = Comp(0, fin["s1"], 4); P = [DM, BB, FA, CC]
    for i, ch in enumerate(P):
        arp(tec, "piano", ch, c, i, (0, 2, 3, 5, 3, 2, 3, 6) if i else (None, None, 0, 2, 3, 5, 3, 2), 60); orq.nota("contra", ch[0] - (12 if ch[0] > 48 else 0), c(i), c.L * .95, 62); acorde(orq, "cuerdas", ch, c(i), c.L, 58 + 9 * i, (60 + 8 * i, 92 + 8 * i)); [tec.nota("cbajo", ch[0] - 12, c(i, q), c.b * 1.6, 74) for q in (0, 2.5)]
    frase(MOT, .12, c.b, lambda n, t, d, p: tec.nota("vibra", n, t, d * 1.8, 82)); frase(RES, c(2), c.b, lambda n, t, d, p: orq.nota("clarinete", n, t, d, 82)); [bat.nota("bat", ESCO, c(i, q), .3, 34) for i in range(1, 4) for q in (1, 3)]; [bat.nota("bat", RIDE, c(i, q), .3, 38) for i in range(1, 4) for q in (0, 1, 1.67, 2, 3, 3.67)]
    [orq.nota("timbal", 38, fin["s1"] - 1. + k * .062, .07, 26 + k * 4, .002) for k in range(16)]


def s2():
    a, z = ini["s2"], fin["s2"]; tr, de, ac, pr = dice("s2", "traslado") - .2, dice("s2", "desde") - .1, dice("s2", "acontecimiento") - .25, dice("s2", "protagonista") - .1
    x = Comp(a, tr, 3); orq.nota("timbal", 38, a, 1.4, 96); bat.nota("bat", CRASH2, a, 3, 54)
    for i, ch in enumerate((DM, GM, BB)):
        acorde(orq, "cuerdas", ch, x(i), x.L, 66, (66, 96)); [orq.nota("chelo", n, x(i, q / 2), x.b * .4, 62 + (12 if q % 4 == 0 else 0)) for q, n in enumerate((ch[0], ch[0], ch[1], ch[0], ch[0], ch[1], ch[0], ch[1]))]; [bat.nota("bat", CAJA, x(i, q), .1, v) for q, v in ((0, 40), (1, 30), (1.5, 26), (2, 38), (3, 30), (3.25, 24), (3.5, 28), (3.75, 32))]
    frase(MOT, x(1), x.b, lambda n, t, d, p: orq.nota("oboe", n, t, d, 80), hasta=tr)
    # el peso de la piedra: metales graves, timbales y un pulso que tira
    y = Comp(tr, ac, 4)
    for i, ch in enumerate((DM, BB, GM, A7)):
        v = 74 + 8 * i; [orq.nota("chelo", ch[0] + (0, 7, 12, 7)[q % 4] - (12 if ch[0] > 52 else 0), y(i, q / 2), y.b * .42, v) for q in range(8)]; acorde(orq, "metales", ch[:3], y(i), y.L, v - 4, (70, 106)); acorde(orq, "cuerdas", ch, y(i), y.L, v, (80, 112)); orq.nota("contra", ch[0] - 12, y(i), y.L * .96, v); [orq.nota("timbal", 38 if i != 3 else 45, y(i, q), .6, v + 6) for q in (0, 1.5, 2, 3)]; pe(y, i, ((0, 0), (2, 0), (3.5, 1)), -6)
    frase([(62, 2), (65, 1), (67, 1), (69, 4), (70, 2), (67, 2), (69, 4)], y(0), y.b, lambda n, t, d, p: (orq.nota("corno", n, t, d * 1.02, 100), orq.nota("trombon", n - 12, t, d, 88)))
    # la llegada: tema completo
    w = Comp(ac, z, 3)
    for i, ch in enumerate((DM, BB, FA)):
        v = (112, 104, 76)[i]; acorde(orq, "cuerdas", ch, w(i), w.L, v, (90, 116) if i < 2 else (100, 52)); orq.nota("contra", ch[0] - 12, w(i), w.L * .96, v)
        if i < 2: acorde(orq, "metales", ch[:3], w(i), w.L, 92, (84, 112)); acorde(orq, "coro", ch[1:], w(i), w.L, 84); [orq.nota("timbal", 38, w(i, q), .6, 106) for q in (0, 2, 3)]; pe(w, i, ((0, 0), (1.5, 1), (2, 0), (3, 1)), -4)
    bat.nota("bat", CRASH, ac, 3, 92); frase(MOT, ac, w.b, lambda n, t, d, p: (orq.nota("violin", n + 12, t, d, 106), orq.nota("trompeta", n, t, d, 92))); frase([(69, 1), (72, 1), (77, 2)], w(2), w.b, lambda n, t, d, p: tec.nota("vibra", n, t, d * 2, 74))


def s3():
    a, z = ini["s3"], fin["s3"]; en, la, si, di = dice("s3", "encontraron") - .15, dice("s3", "La", 4) - .15, dice("s3", "siguiera") - .1, dice("s3", "dirigido") - .1
    x = Comp(a, en, 2)      # la calle: bajo eléctrico, Rhodes y platillo cerrado
    for i, ch in enumerate((DM, GM)):
        [baj.nota("bajo", ch[0] - 12 + s + (12 if ch[0] < 45 else 0), x(i, q), x.b * .45, 96) for q, s in ((0, 0), (.75, 0), (1.5, 7), (2, 10), (2.75, 7), (3.5, 5))]; [tec.nota("rhodes", n + 12, x(i, q), x.b * .7, 74) for q in (0, 1.5, 3) for n in ch[1:]]; [bat.nota("bat", HH if q % 4 != 3 else HHO, x(i, q / 4), .1, 56 + 14 * (q % 2 == 0)) for q in range(16)]; [bat.nota("bat", BOMBO, x(i, q), .2, 88) for q in (0, 1.75, 2.5)]; [bat.nota("bat", CAJA, x(i, q), .2, 84) for q in (1, 3)]
    y = Comp(en, la, 2)     # bajo la calle
    for i, ch in enumerate((DM, BB)): acorde(orq, "tremolo", ch, y(i), y.L, 80, (48 + 30 * i, 96 + 14 * i)); acorde(orq, "coro", ch[1:], y(i), y.L, 72 + 14 * i, (50, 104)); sin.pon(almohada((ch[0] - 12, ch[1], ch[2]), y.L + 1.2, .9, 1.2, 2.6, 30 + i), y(i) - .2, -6); orq.nota("contra", ch[0] - 12, y(i), y.L, 78)
    ant.pon(huehuetl(55, 1.6), en, -2); frase([(74, 1.5), (72, .5), (69, 2), (70, 1), (72, 1), (74, 3)], y(0, .5), y.b, oc(-10, .1, "flauta"), hasta=la); [orq.nota("arpa", n, y(1) + k * .07, 1.6, 66) for k, n in enumerate((58, 62, 65, 69, 74, 77))]
    w = Comp(la, si, 2)     # prensa y televisión
    for i, ch in enumerate((GM, CC)):
        arp(tec, "marimba", ch, w, i, (0, 2, 3, 2, 1, 3, 2, 3), 68, tr=12); [baj.nota("bajo", ch[0] - (12 if ch[0] > 45 else 0), w(i, q), w.b * .6, 88) for q in (0, 1.5, 3)]; acorde(orq, "cuerdas", ch, w(i), w.L, 62); [bat.nota("bat", ARO, w(i, q), .1, 58) for q in (1, 2.5, 3)]; [bat.nota("bat", HH, w(i, q / 2), .1, 48) for q in range(8)]
    h = Comp(si, z, 2)      # reconstrucción y créditos
    for i, ch in enumerate((BB, FA)):
        v = 104 - 22 * i; acorde(orq, "cuerdas", ch, h(i), h.L, v, (84, 114) if i == 0 else (104, 60)); acorde(orq, "coro", ch[1:], h(i), h.L, v - 4); orq.nota("contra", ch[0] - 12, h(i), h.L * .96, v - 8)
        if i == 0: acorde(orq, "metales", ch[:3], h(i), h.L, 90); pe(h, i, ((0, 0), (.75, 1), (1.5, 0), (2, 0), (2.75, 1), (3.5, 1)), -5); [ant.pon(lengueta(n, k=1), h(i, q), -11, .3) for q, n in ((.5, 62), (1, 57), (1.5, 62), (2.5, 57), (3, 62))]
    bat.nota("bat", CRASH, si, 3, 80); frase([(74, 1), (76, .5), (77, 1.5), (79, 1), (81, 2), (77, 2)], si, h.b, lambda n, t, d, p: (orq.nota("violin", n, t, d, 100), orq.nota("corno", n - 12, t, d, 92)), hasta=z)


def s4():
    a, z = ini["s4"], fin["s4"]; fi, co, sa, sq = dice("s4", "una") - .15, dice("s4", "La", 5) - .2, dice("s4", "y", 2) - .1, dice("s4", "saqueo") + .05
    x = Comp(a, fi, 4)      # balada de los noventa: piano, colchón sintético y caja con cola
    for i, ch in enumerate((BB, CC, AM, DM)):
        sin.pon(almohada((*ch, ch[2] + 12), x.L + 1., .35, .9, 6.5, 44 + i), x(i) - .05, -9); arp(tec, "rhodes", ch, x, i, (0, 1, 2, 3, 2, 3, 5, 3), 74); [baj.nota("bajo", ch[0] - (12 if ch[0] > 45 else 0), x(i, q), x.b * 1.3, 88) for q in (0, 2.5)]; [bat.nota("bat", BOMBO, x(i, q), .2, 84) for q in (0, 2.5)]; [bat.nota("bat", CAJA, x(i, q), .3, 80) for q in (2,)]; [bat.nota("bat", HH, x(i, q / 2), .1, 46) for q in range(8)]; i > 1 and acorde(orq, "cuerdas", ch, x(i), x.L, 78)
    frase([(77, 1.5), (76, .5), (77, 1), (81, 1), (79, 1.5), (77, .5), (76, 2), (72, 1), (76, 1), (74, .5), (72, .5), (69, 1), (74, 4)], x(0), x.b, lambda n, t, d, p: tec.nota("piano", n, t, d * 1.3, 90))
    y = Comp(fi, co, 2)     # aventura
    for i, ch in enumerate((DM, A7)): [orq.nota("chelo", ch[0] + s, y(i, q / 2), y.b * .4, 96) for q, s in enumerate((0, 0, 3, 0, 5, 3, 2, 0) if i == 0 else (0, 0, 4, 0, 7, 4, 1, 0))]; acorde(orq, "tremolo", ch, y(i), y.L, 86, (64, 104)); [orq.nota("timbal", 38 if i == 0 else 45, y(i, q), .5, 96) for q in (0, .5, 2, 3)]; pe(y, i, ((0, 0), (.75, 1), (1.5, 0), (2.25, 1), (3, 0), (3.5, 1)), -7)
    frase([(62, 1), (65, .5), (69, 1.5), (68, 1), (69, 1), (73, 1), (76, 2)], fi, y.b, lambda n, t, d, p: (orq.nota("trombon", n - 12, t, d, 94), orq.nota("corno", n, t, d, 96)), hasta=co)
    w = Comp(co, sa, 2)     # trabajo de campo
    for i, ch in enumerate((GM, BB)): arp(tec, "marimba", ch, w, i, (0, 2, 1, 3, 2, 3, 1, 2), 72); [orq.nota("pizz", ch[0], w(i, q), .3, 76) for q in (0, 1.5, 2, 3)]; acorde(orq, "cuerdas", ch, w(i), w.L, 58); [ant.pon(semillas(q % 4), w(i, q / 2), -20) for q in range(8)]
    sin.pon(almohada((38, 45, 53, 57), z - sa + 1., .5, 1.2, 2.4, 49), sa - .1, -4); orq.nota("contra", 26 + 12, sa, sq - sa, 72); frase([(69, 1), (74, 1), (76, .5), (77, 2)], sa, .42, oc(-8, 0), hasta=sq); ant.pon(huehuetl(55, 1.6), sq, -1); ant.pon(soplo(62, 1.5, "ocarina", None, 9), sq + .1, -11)


def s5():
    a, z = ini["s5"], fin["s5"]; c = Comp(a, z, 8); P = [FA, CC, DM, BB, FA, CC, GM, CC]
    for i, ch in enumerate(P):
        k = i / 7; arp(tec, "marimba", ch, c, i, (0, 2, 3, 2, 5, 3, 2, 3), 70); [orq.nota("pizz", ch[0] - (12 if ch[0] > 48 else 0), c(i, q), .3, 80) for q in (0, 1.5, 2, 3.5)]; acorde(orq, "cuerdas", ch, c(i), c.L, 60 + 30 * k, (66, 92 + 18 * k)); orq.nota("contra", ch[0] - (12 if ch[0] > 48 else 0), c(i), c.L * .95, 62 + 20 * k)
        if i: [ant.pon(semillas(q % 4), c(i, q / 2), -19 + 3 * (q % 2), .35) for q in range(8)]; [ant.pon(lengueta(n, k=1), c(i, q), -13, -.35) for q, n in ((0, 65), (.75, 60), (1.5, 65), (2.5, 60), (3, 65), (3.5, 60))]
        if i > 2: pe(c, i, ((0, 0), (1.5, 1), (2, 0), (3.5, 1)), -10); [bat.nota("bat", BOMBO, c(i, q), .2, 76) for q in (0, 2)]; [baj.nota("bajo", ch[0] - (12 if ch[0] > 45 else 0), c(i, q), c.b * .8, 82) for q in (0, 1.5, 2.5)]
        if i > 4: acorde(orq, "metales", ch[:3], c(i), c.L, 60 + 10 * (i - 4), (64, 104))
    M = [(72, 1), (77, 1), (79, .5), (81, 1.5), (79, 1), (76, 1), (77, 2)]; R = [(81, 1), (79, .5), (77, .5), (74, 1), (72, 1), (74, 2), (77, 1), (79, 1)]
    frase(M, c(0), c.b, lambda n, t, d, p: orq.nota("clarinete", n, t, d, 84)); frase(R, c(2), c.b, lambda n, t, d, p: (orq.nota("flauta", n, t, d, 88), orq.nota("clarinete", n - 12, t, d, 74))); frase(M, c(4), c.b, lambda n, t, d, p: (orq.nota("violin", n, t, d, 96), orq.nota("corno", n - 12, t, d, 80))); frase(R, c(6), c.b, lambda n, t, d, p: (orq.nota("violin", n, t, d, 100), orq.nota("flauta", n + 12, t, d, 80)))


def s6():
    a, z = ini["s6"], fin["s6"]; me, tu, en, nu = dice("s6", "preguntas") - .1, dice("s6", "divulgarse") - .15, dice("s6", "entretenimiento") - .1, dice("s6", "nuevas") - .55; c = Comp(a, me, 7); P = [FA, BB, FA, CC, FA, GM, CC]
    for i, ch in enumerate(P):
        arp(tec, "kalimba", ch, c, i, (0, 2, 3, 1, 5, 3, 2, 3), 86); [orq.nota("pizz", n, c(i, q), .25, 84) for q, n in ((0, ch[0]), (1, ch[1]), (2, ch[0]), (3, ch[1]))]; [tec.nota("nylon", n, c(i, q), .3, 70) for q in (.5, 1.5, 2.5, 3.5) for n in ch[1:]]
        if i: [sin.pon(palma_e(q), c(i, q), -15, .2 * (-1) ** q) for q in (1, 3)]; [ant.pon(semillas(q % 4), c(i, q / 2), -19 + 3 * (q % 2), -.3) for q in range(8)]; [baj.nota("bajo", ch[0] - (12 if ch[0] > 45 else 0), c(i, q), c.b * .6, 88) for q in (0, 1.5, 2, 3.5)]; [ant.pon(huehuetl(98, k=1), c(i, q), -13) for q in (0, 2)]
    frase([(72, .5), (77, .5), (79, .5), (81, 1), (79, .5), (77, 1), (74, .5), (77, .5), (74, .5), (72, 2.5)], c(0), c.b, oc(-7, .1)); frase([(72, .5), (77, .5), (79, .5), (81, 1), (84, .5), (81, 1), (79, 1), (76, .5), (77, .5), (79, 2)], c(2), c.b, lambda n, t, d, p: (tec.nota("glock", n + 12, t, d, 66), ant.pon(soplo(n, d * .95, "ocarina", p, int(t * 90)), t, -8))); frase([(81, .5), (79, .5), (77, 1), (72, .5), (74, .5), (77, 1), (70, .5), (74, .5), (77, 1), (79, 2), (76, 1), (79, 1), (84, 2)], c(4), c.b, lambda n, t, d, p: orq.nota("flauta", n, t, d, 92), hasta=me)
    y = Comp(me, tu, 3)     # las preguntas se vuelven lugares
    for i, ch in enumerate((DM, CC, BB)): acorde(orq, "cuerdas", ch, y(i), y.L, 84, (76, 106)); arp(tec, "kalimba", ch, y, i, (0, 2, 3, 1, 5, 3, 2, 3), 80); pe(y, i, ((0, 0), (.75, 1), (1.5, 1), (2, 0), (3, 0), (3.5, 1)), -6); [ant.pon(lengueta(n, k=1), y(i, q), -9, .3) for q, n in ((0, 62), (.75, 57), (1.5, 62), (2, 62), (2.5, 57), (3.25, 62))]; orq.nota("contra", ch[0] - (12 if ch[0] > 45 else 0), y(i), y.L * .95, 78); [ant.pon(cascabel(q), y(i, q), -14, -.3) for q in range(4)]
    frase(MOT + RES, me, y.b, lambda n, t, d, p: ant.pon(soplo(n, d * .95, "flauta", p, int(t * 90)), t, -6), hasta=tu)
    acorde(orq, "coro", (57, 62, 65), tu, en - tu, 84, (56, 108)); acorde(orq, "tremolo", (50, 57, 65), tu, en - tu, 74); ant.pon(huehuetl(55, 1.6), tu, -2); sin.pon(almohada((38, 45, 53), en - tu + 1, .4, 1., 2.4, 66), tu, -7)
    w = Comp(en, z, 2)
    for i, ch in enumerate((BB, FA)): acorde(orq, "cuerdas", ch, w(i), w.L, 86, (74, 108) if i == 0 else (108, 60)); orq.nota("contra", ch[0] - 12, w(i), w.L * .96, 78); arp(tec, "piano", ch, w, i, (0, 2, 3, 5, 3, 2, 3, 6), 66)
    frase([(74, 1), (77, 1), (79, .5), (81, 1.5), (79, 1), (77, 3)], en, w.b, lambda n, t, d, p: (orq.nota("violin", n, t, d, 92), tec.nota("celesta", n + 12, t, d, 62)), hasta=z)


def s7():
    a, z = ini["s7"], fin["s7"]; tb, co, so, tj = dice("s7", "También") - .15, dice("s7", "contribuyendo") - .15, dice("s7", "sociedades") - .4, dice("s7", "trabajo") - .3; c = Comp(a, so, 6); P = [DM, DM, GM, BB, GM, A7]; tmp = Audio()
    for i, ch in enumerate(P):
        sin.pon(almohada((ch[0] - (12 if ch[0] > 45 else 0), *ch[1:]), c.L + 1.4, .7, 1.2, 3.2, 70 + i), c(i) - .15, -6); [sin.pon(sierra(ch[0] - (12 if ch[0] > 45 else 0), c.b * .4, 3.2, .2, 14), c(i, q / 2), -12 + (2 if q % 4 == 0 else 0)) for q in range(8)]
        if c(i) > tb - .2: [tmp.pon(sierra(ch[s % 4] + 12, c.b * .2, 5, .14), c(i, q / 2 + .25), -14) for q, s in enumerate((0, 2, 3, 1, 2, 3, 0, 2))]; [bat.nota("bat", ARO, c(i, q), .1, 50) for q in (1, 2.5, 3.75)]; acorde(orq, "tremolo", ch, c(i), c.L, 62, (50, 92))
        ant.pon(huehuetl(55, 1.6), c(i), -7)
    sin.x += eco(tmp.x, c.b * .75, .45, 5); e = Audio(); frase([(69, 2), (74, 2), (76, 1), (77, 3), (76, 2), (72, 2), (74, 4)], c(0, 1), c.b, lambda n, t, d, p: e.pon(soplo(n, d * .95, "flauta", p, int(t * 90)), t, -11), hasta=so); ant.x += eco(e.x, c.b * .75, .45, 4, 2400)
    h = Comp(so, z, 2)      # el presente: la armonía se abre
    for i, ch in enumerate((FA, CC)): acorde(orq, "cuerdas", ch, h(i), h.L, 90, (72, 110)); orq.nota("contra", ch[0] - 12, h(i), h.L * .96, 78); arp(tec, "marimba", ch, h, i, (0, 2, 3, 2, 5, 3, 2, 3), 70); pe(h, i, ((0, 0), (1.5, 1), (2, 0), (3, 1)), -9)
    frase([(72, 1), (77, 1), (79, .5), (81, 1.5), (79, 1), (76, 1), (79, 2)], so, h.b, lambda n, t, d, p: orq.nota("violin", n, t, d, 96), hasta=z)


def s8():
    a, z = ini["s8"], fin["s8"]; po = dice("s8", "Porque") - .15; c = Comp(a, po, 4); P = [DM, BB, FA, CC]; tmp = Audio()
    for i, ch in enumerate(P):
        for q in range(16): tmp.pon(sierra(ch[(0, 2, 3, 1)[q % 4]] + 12 * (1 + (q // 4) % 2), c.b * .21, 4 + 1.5 * i, .15), c(i, q / 4), -10 + (2 if q % 4 == 0 else 0))
        sin.pon(almohada(ch, c.L + 1., .4, .9, 5, 80 + i), c(i) - .1, -9); [sin.pon(bombo_e(), c(i, q), -6) for q in range(4)] if i else None; [sin.pon(plato_e(q), c(i, q + .5), -15) for q in range(4)]; [baj.nota("bajo", ch[0] - (12 if ch[0] > 45 else 0), c(i, q), c.b * .5, 90) for q in (0, .75, 1.5, 2.5, 3)]; i > 1 and acorde(orq, "cuerdas", ch, c(i), c.L, 72 + 8 * i)
    sin.x += eco(tmp.x, c.b * .75, .38, 4); frase(MOT + RES, c(0), c.b, lambda n, t, d, p: tec.nota("vibra", n, t, d * 1.6, 78), hasta=po)
    h = Comp(po, z, 4)
    for i, ch in enumerate((BB, CC, DM, FA)):
        v = 88 + 8 * i; acorde(orq, "cuerdas", ch, h(i), h.L, v, (78, 116)); acorde(orq, "coro", ch[1:], h(i), h.L, v - 6); acorde(orq, "metales", ch[:3], h(i), h.L, v - 14, (68, 110)); orq.nota("contra", ch[0] - 12, h(i), h.L * .96, v); pe(h, i, ((0, 0), (.75, 1), (1.5, 0), (2, 0), (2.75, 1), (3.5, 1)), -6); [orq.nota("timbal", 38 if i != 3 else 41, h(i, q), .5, v) for q in (0, 3)]
        for q in range(8): sin.pon(sierra(ch[(0, 2, 3, 1)[q % 4]] + 12, h.b * .4, 6, .16), h(i, q / 2), -15)
    frase([(74, 1), (77, 1), (79, .5), (81, 1.5), (79, 1), (77, 1), (76, 2), (74, 1), (76, 1), (77, .5), (79, 1.5), (81, 3), (84, 1)], po, h.b, lambda n, t, d, p: (orq.nota("violin", n, t, d, 108), orq.nota("trompeta", n - 12, t, d, 92), orq.nota("corno", n - 12, t, d, 96)), hasta=z - .1); bat.nota("bat", CRASH, po, 3, 84)


def s9():
    a, z, T = ini["s9"], fin["s9"], TL["duracion"]; b = (z - a) / 8; frase(MOT, a + .05, b, lambda n, t, d, p: tec.nota("piano", n, t, d * 1.7, 78), hasta=z - .35); [tec.nota("piano", n, a + q * b, b * 3.4, 54) for q, ch in ((0, (50, 57)), (4, (46, 53))) for n in ch]; [orq.nota("cuerdas", n, a + 1, z - a - 1.5, 44) for n in (62, 65)]
    t = z + .32; ant.pon(huehuetl(55, 1.6), t, 0); orq.nota("timbal", 38, t, 2, 90); [orq.nota("cuerdas", n, t, T - t, 84) for n in (50, 57, 62, 66, 69)]; orq.expr("cuerdas", t + .2, t + 5., 110, 14); orq.nota("contra", 38, t, 4., 82); sin.pon(almohada((38, 50, 57, 64, 66), T - t + .6, .3, 2.6, 3.6, 99), t, -5); [orq.nota("arpa", n, t + .5 + k * .09, 2.5, 66) for k, n in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]
    e = Audio(); frase([(69, 1), (74, 1), (76, .5), (78, 1.5), (76, 1), (74, 3)], t + 1.1, .55, lambda n, t_, d, p: (e.pon(soplo(n, d * .95, "ocarina", p, int(t_ * 90)), t_, -9), tec.nota("vibra", n, t_, d * 2, 62))); ant.x += eco(e.x, .5, .45, 4, 2400)


if __name__ == "__main__":
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9): f()
    PAN = dict(violin=46, cuerdas=64, tremolo=60, chelo=78, contra=82, corno=52, trompeta=74, trombon=78, metales=70, oboe=58, clarinete=68, flauta=56, arpa=36, pizz=74, kalimba=46, marimba=80, vibra=78, glock=40, celesta=44, nylon=88, piano=58, rhodes=50, timbal=70)
    ps = []; met = Midi(); met.ev = {k: orq.ev.pop(k) for k in ("corno", "trompeta", "trombon", "metales", "timbal", "coro") if k in orq.ev}
    for n, m, kit, rev in (("orquesta", orq, 0, 1), ("metales", met, 0, 1), ("teclas", tec, 0, 1), ("bajo", baj, 0, 0), ("bateria", bat, 0, 0)):
        m.guarda(D / f"{n}.mid", PAN, kit); ps.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-R", str(rev), "-C", "0", "-o", "synth.reverb.room-size=0.7", "-o", "synth.reverb.level=0.3", "-o", "synth.polyphony=512", "-T", "wav", "-O", "s24", "-F", str(D / f"{n}.wav"), SF, str(D / f"{n}.mid")]))
    sf.write(D / "antiguos.wav", ant.x, SR, subtype="FLOAT"); sf.write(D / "sintes.wav", sin.x, SR, subtype="FLOAT")
    assert not max(p.wait() for p in ps)
    for f in sorted(D.glob("*.wav")): x, _ = sf.read(f); print(f"{f.stem:10s} {len(x) / SR:6.1f} s  pico {np.abs(x).max():.2f}  RMS {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):.1f} dB")
