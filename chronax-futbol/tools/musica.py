"""Partitura original del reel. Un tema de cuatro compases en re menor pasa por toda la pieza: percusión de estadio y
metales en la introducción, parches y madera para el juego de pelota, banda deportiva para los uniformes, pulso urbano para
los clubes, orquesta para los estadios, sintetizadores para los balones, piano y cuerdas para la reflexión y un final en
crescendo que resuelve en re mayor.
No cita himnos, cánticos ni temas de transmisiones deportivas. Los timbres de soplo, parche y madera son una evocación, no
una reconstrucción de música prehispánica.

La orquesta, el bajo y la batería se ejecutan con FluidSynth (MuseScore General, licencia MIT); lo demás se sintetiza aquí.
Escribe audio-src/musica/{orquesta,metales,teclas,bajo,bateria,antiguos,sintes}.wav     Uso: python tools/musica.py
"""
import json, re, subprocess
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy import signal

R = Path(__file__).resolve().parent.parent; D = R / "audio-src/musica"; D.mkdir(parents=True, exist_ok=True); SR = 48000
SF = next(p for p in ("/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "/usr/share/sounds/sf2/MuseScore_General_Full.sf2", "/usr/share/sounds/sf2/FluidR3_GM.sf2") if Path(p).exists())
TL = json.loads((R / "src/data/timeline.json").read_text()); ESC = {e["id"]: e for e in TL["escenas"]}; N = int((TL["duracion"] + 1) * SR); rng = np.random.default_rng(1998)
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


# ------------------------------------------------------------------ ayudas de composición
class Comp:
    """Compás regular entre t0 y t1."""
    def __init__(s, t0, t1, n, k=4): s.t0, s.n, s.k = t0, n, k; s.L = (t1 - t0) / n; s.b = s.L / k
    def __call__(s, c, q=0.): return s.t0 + c * s.L + q * s.b


BOMBO, CAJA, ARO, HH, HHO, RIDE, CRASH, CRASH2, ESCO, SHK = 36, 38, 37, 42, 46, 51, 49, 57, 40, 82
ini = {k: e["ini"] for k, e in ESC.items()}; fin = {k: e["fin"] for k, e in ESC.items()}
# tema: cuatro compases en re menor, con salto de cuarta y síncopa; RES responde y LAR es la versión amplia
MOT = [(74, 1.5), (69, .5), (74, 1), (77, 1), (76, 1.5), (72, .5), (69, 2)]
RES = [(70, 1.5), (74, .5), (77, 1), (81, 1), (79, 2), (76, 2)]
LAR = [(74, 3), (69, 1), (74, 2), (77, 2), (76, 3), (72, 1), (69, 4), (70, 3), (74, 1), (77, 2), (81, 2), (79, 4), (76, 4)]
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


DMAY = (50, 57, 62, 66)
oc = lambda g=-9, pan=.15, tipo="ocarina": (lambda n, t, d, p: ant.pon(soplo(n, d * .96, tipo, p, int(t * 100)), t, g, pan))


def parches(c, i, qs, g=-9):
    for q, k in qs: ant.pon(huehuetl(70 if k == 0 else 98, k=k), c(i, q) + rng.normal(0, .004), g, -.12 if k else .08)


def grada(c, i, g=-10, palmas=(1, 3), bombos=(0, 1.5, 2.5)):
    """Percusión de tribuna: bombos graves en síncopa y palmas dobladas con pequeñas diferencias de ataque."""
    for q in bombos: ant.pon(huehuetl(52, 1.1, 2), c(i, q), g + 2); sin.pon(bombo_e(), c(i, q), g - 1)
    for q in palmas: [sin.pon(palma_e(k), c(i, q) + abs(rng.normal(0, .011)), g - 1 - k, (-.7, -.3, .25, .65)[k]) for k in range(4)]


def banda(c, i, v=88, hh=2, caja=(1, 3), bombo=(0, 1.5, 2)):
    for q in bombo: bat.nota("bat", BOMBO, c(i, q), .2, v + 8, .003)
    for q in caja: bat.nota("bat", CAJA, c(i, q), .2, v + 4, .003)
    for q in range(4 * hh): bat.nota("bat", HHO if q == 4 * hh - 1 else HH, c(i, q / hh), .1, v - 26 + (12 if q % hh == 0 else 0), .004)


def bajo8(c, i, r, v=88, pat=(0, .75, 1.5, 2, 2.75, 3.5)):
    for q in pat: baj.nota("bajo", r if r < 46 else r - 12, c(i, q), c.b * .42, v)


def golpe(t, v=100, n=38): orq.nota("timbal", n, t, 1.6, v); orq.nota("contra", n, t, 1.2, v - 8); bat.nota("bat", CRASH, t, 2.5, v - 22)


def redoble(t0, t1, a=30, b=104, n=38):
    k = int((t1 - t0) / .062)
    for j in range(k): orq.nota("timbal", n, t0 + (t1 - t0) * j / k, .09, a + (b - a) * (j / k) ** 1.5, .003)


def ostinato(m, ins, ch, c, i, v): [m.nota(ins, ch[(0, 2, 1, 2, 3, 2, 1, 2)[q]] + 12, c(i, q / 2), c.b * .42, v + (12 if q in (0, 3, 6) else 0)) for q in range(8)]


def s1():
    a, z, d = 0., fin["s1"], dice("s1", "Desde") - .12; sin.pon(almohada((38, 45, 50, 57), d + 1.6, .25, 1.4, 4, 1), 0, -4); golpe(.05, 104); orq.nota("tremolo", 62, .1, d, 58); orq.nota("tremolo", 69, .1, d, 54); orq.expr("tremolo", .1, d, 50, 116)
    q = Comp(a + .05, d, 2); [grada(q, i, -9, (3,) if i == 0 else (1, 3), (0, 1.5, 2.5)) for i in range(2)]; frase([(62, 1.5), (57, .5), (62, 1), (65, 1), (64, 2), (69, 2)], a + .05, q.b, lambda n, t, d2, p: orq.nota("corno", n, t, d2, 88), hasta=d); redoble(d - .9, d - .03, 26, 92)
    c = Comp(d, z, 4)
    for i, ch in enumerate((DM, CC, BB, A7)):
        grada(c, i, -8); banda(c, i, 80 + 3 * i); bajo8(c, i, ch[0]); acorde(orq, "cuerdas", ch, c(i), c.L, 78 + 5 * i, (72, 112)); ostinato(orq, "chelo", ch, c, i, 74); i == 0 and golpe(c(0), 100)
    frase(MOT + RES, d, c.b, lambda n, t, d2, p: (orq.nota("trompeta", n - 12, t, d2 * .95, 92), orq.nota("corno", n - 12, t, d2, 92)), hasta=z - .1); redoble(z - 1.1, z - .02, 26, 100, 33)


def s2():
    a, z = ini["s2"], fin["s2"]; c = Comp(a, z, 6); P = (DM, DM, BB, CC, DM, A7); sin.pon(almohada((38, 50, 57, 64), c.L * 3 + 1, 1., 1.4, 3.5, 2), a - .2, -6); sin.pon(almohada((46, 53, 60, 65), c.L * 3 + .6, 1., 1.2, 3.5, 3), c(3) - .3, -7); golpe(a, 92)
    for i, ch in enumerate(P):
        parches(c, i, ((0, 0), (.75, 1), (1.5, 0), (2, 1), (2.5, 0), (3, 0), (3.5, 1)), -7 if i > 1 else -9)
        for q, s in enumerate((0, None, 7, 0, None, 7, 0, 5)): s is not None and ant.pon(lengueta(50 + s, k=q % 3), c(i, q / 2), -13, .3)
        for q in range(8): ant.pon(semillas(q % 5), c(i, q / 2), -17 + (3 if q % 2 else 0), -.45)
        i % 2 == 1 and ant.pon(cascabel(i), c(i, 3), -12, .5); i > 2 and acorde(orq, "cuerdas", ch, c(i), c.L, 60 + 4 * i, (56, 92)); i > 2 and orq.nota("contra", ch[0] - 12, c(i), c.L * .95, 70)
    ant.pon(soplo(45, 2.4, "caracol", 43, 5), a + .15, -9, -.3); frase([(None, 4), (69, 1.5), (72, .5), (74, 2), (72, 1), (69, 1), (67, 2), (65, 1.5), (69, .5), (72, 2)], a, c.b, oc(-10), hasta=z - 1); redoble(z - 1., z - .02, 24, 92)


def s3():
    a, q, m, z = ini["s3"], dice("s3", "Décadas") - .1, dice("s3", "Para") - .12, fin["s3"]; c = Comp(a, q, 3); golpe(a, 102)
    for i, ch in enumerate((DM, BB, CC)): banda(c, i, 88); grada(c, i, -12, (3,)); bajo8(c, i, ch[0], 92); acorde(orq, "cuerdas", ch, c(i), c.L, 80); [orq.nota("metales", n, c(i, u), c.b * .3, 82) for u in (0, 1.5) for n in ch[1:]]
    frase(MOT, a, c.b, lambda n, t, d, p: (orq.nota("trompeta", n - 12, t, d * .9, 96), orq.nota("violin", n, t, d, 84)), hasta=q)
    c = Comp(q, m, 4)
    for i, ch in enumerate((GM, DM, BB, A7)): banda(c, i, 78, 2, (2,), (0, 2.5)); bajo8(c, i, ch[0], 80, (0, 1.5, 2.5)); acorde(orq, "cuerdas", ch, c(i), c.L, 68, (60, 100)); arp(tec, "vibra", ch, c, i, (0, 2, 3, 2, 1, 2, 3, 5), 62); parches(c, i, ((0, 0), (1.5, 1), (3, 0)), -13)
    frase([(77, 2), (74, 1), (76, 1), (74, 3), (69, 1), (70, 1.5), (74, .5), (77, 2), (76, 2), (73, 2)], q, c.b, oc(-11), hasta=m - .1); redoble(m - .9, m - .02, 24, 96)
    c = Comp(m, z, 3); golpe(m, 106)
    for i, ch in enumerate((DM, BB, A7)): banda(c, i, 92); grada(c, i, -10); bajo8(c, i, ch[0], 94); acorde(orq, "cuerdas", ch, c(i), c.L, 88, (78, 116)); acorde(orq, "coro", ch[1:], c(i), c.L, 70); ostinato(orq, "chelo", ch, c, i, 80)
    frase(MOT + RES, m, c.b, lambda n, t, d, p: (orq.nota("trompeta", n - 12, t, d * .95, 98), orq.nota("corno", n - 12, t, d, 96), orq.nota("violin", n, t, d, 90)), hasta=z - .1)


def s4():
    a, z = ini["s4"], fin["s4"]; T = [a, dice("s4", "Los", 2) - .12, dice("s4", "Pumas") - .12, dice("s4", "el") - .12, dice("s4", "mientras") - .12, z]; NC = (2, 2, 2, 2, 2); tmp = Audio(); golpe(a, 94)
    PR = ((DM, CC), (DM, BB), (FA, CC), (GM, DM), (BB, A7))
    for k in range(5):
        c = Comp(T[k], T[k + 1], NC[k]); k and golpe(T[k], 84)
        for i in range(NC[k]):
            ch = PR[k][i]; [sin.pon(bombo_e(), c(i, q), -6) for q in (0, 1.5, 2.5)]; [sin.pon(palma_e(q), c(i, q), -9) for q in (1, 3)]; [sin.pon(plato_e(q, .03 if q % 4 != 2 else .07), c(i, q / 2), -15) for q in range(8)]; bajo8(c, i, ch[0], 94, (0, .75, 1.5, 2.5, 3)); acorde(orq, "cuerdas", ch, c(i), c.L, 62 + 4 * k, (60, 98))
            if k == 1: parches(c, i, ((0, 0), (.75, 1), (1.5, 1), (2.5, 0), (3, 1), (3.5, 1)), -8); [ant.pon(lengueta(50 + s, k=q % 3), c(i, q / 2), -11, .3) for q, s in enumerate((0, 3, 0, 7, 0, 3, 0, 5))]
            elif k == 2: arp(tec, "marimba", ch, c, i, (0, 2, 3, 2, 5, 3, 2, 3), 84)
            elif k == 3: [orq.nota("metales", n, c(i, u), c.b * .28, 90) for u in (0, .75, 1.5) for n in ch[1:]]
            else: [ant.pon(lengueta(ch[(0, 2, 3, 2, 1, 2, 3, 0)[q]], k=q % 3), c(i, q / 2), -9, .25 * (-1) ** q) for q in range(8)]; arp(tec, "marimba", ch, c, i, (0, 1, 2, 3, 5, 3, 2, 1), 78)
            [tmp.pon(sierra(ch[(0, 2, 3, 1)[q % 4]] + 12, c.b * .3, 5, .12), c(i, q / 2), -15) for q in range(8)]
    sin.x += eco(tmp.x, .36, .35, 4); c = Comp(T[1], T[3], 4); frase(MOT + RES, T[1], c.b, lambda n, t, d, p: tec.nota("vibra", n, t, d * 1.4, 72), hasta=T[3]); redoble(z - 1., z - .02, 24, 98)


def s5():
    a, m, z = ini["s5"], dice("s5", "mientras") - .12, fin["s5"]; c = Comp(a, m, 3); golpe(a, 104)
    for i, ch in enumerate((DM, BB, CC)): acorde(orq, "cuerdas", ch, c(i), c.L, 84 + 4 * i, (76, 114)); acorde(orq, "metales", ch[:3], c(i), c.L, 62, (52, 92)); orq.nota("contra", ch[0] - 12, c(i), c.L * .96, 84); ostinato(orq, "chelo", ch, c, i, 82); [orq.nota("timbal", 38, c(i, q), .6, 74) for q in (0, 1.5, 3)]; parches(c, i, ((0, 0), (1.5, 0), (2, 1), (3, 0)), -11)
    frase(MOT + [(70, 1), (74, 1), (79, 2)], a, c.b, lambda n, t, d, p: (orq.nota("corno", n - 12, t, d, 104), orq.nota("trompeta", n - 12, t, d, 80)), hasta=m)
    s = dice("s5", "la", 2) - .12; c = Comp(m, s, 2)
    for i, ch in enumerate((FA, GM)): acorde(orq, "cuerdas", ch, c(i), c.L, 74, (66, 102)); arp(tec, "marimba", ch, c, i, (0, 2, 3, 2, 1, 2, 3, 5), 66); orq.nota("contra", ch[0] - 12, c(i), c.L * .95, 72); [orq.nota("pizz", ch[(0, 2, 1, 2)[q]], c(i, q), .3, 80) for q in range(4)]
    frase([(72, 1.5), (77, .5), (81, 2), (79, 1), (77, 1), (74, 2)], m, c.b, lambda n, t, d, p: orq.nota("violin", n, t, d, 86), hasta=s); c = Comp(s, z, 2); ant.pon(soplo(50, 1.7, "caracol", 48, 8), s, -10, -.2)
    for i, ch in enumerate((BB, A7)): acorde(orq, "cuerdas", ch, c(i), c.L, 82, (72, 112)); acorde(orq, "coro", ch[1:], c(i), c.L, 66); orq.nota("contra", ch[0] - 12, c(i), c.L * .95, 80); parches(c, i, ((0, 0), (.75, 1), (1.5, 0), (2.5, 1), (3, 0), (3.5, 1)), -9); [ant.pon(cascabel(q), c(i, q), -14, .4) for q in (1, 3)]
    frase([(74, 1.5), (77, .5), (82, 2), (81, 2), (79, 1), (76, 1)], s, c.b, oc(-10, .1, "flauta"), hasta=z - .4); redoble(z - .9, z - .02, 24, 92)


def s6():
    a, b_, l, z = ini["s6"], dice("s6", "El") - .12, dice("s6", "mientras") - .12, fin["s6"]; tmp = Audio(); golpe(a, 92); T = [(a, b_, (DM, BB)), (b_, l, (DM, FA, CC)), (l, z, (GM, BB, A7))]
    for k, (t0, t1, P) in enumerate(T):
        c = Comp(t0, t1, len(P)); k and golpe(t0, 90)
        for i, ch in enumerate(P):
            [sin.pon(bombo_e(), c(i, q), -6) for q in range(4)] if k else parches(c, i, ((0, 0), (1, 1), (1.5, 0), (2.5, 0), (3, 1)), -8); [sin.pon(palma_e(q), c(i, q), -9) for q in (1, 3)] if k else None; [sin.pon(plato_e(q), c(i, q + .5), -14) for q in range(4)]
            bajo8(c, i, ch[0], 92, (0, .5, 1, 1.5, 2, 2.5, 3, 3.5) if k else (0, 1.5, 2.5)); acorde(orq, "cuerdas", ch, c(i), c.L, 66 + 6 * k, (62, 100)); [tmp.pon(sierra(ch[(0, 2, 3, 1)[q % 4]] + 12 * (1 + (q // 4) % 2), c.b * .21, 4 + 1.2 * k, .15), c(i, q / 4), -12) for q in range(16)]
    sin.x += eco(tmp.x, .35, .36, 4); c = Comp(b_, l, 3); frase(MOT + RES[:4], b_, c.b, lambda n, t, d, p: (orq.nota("trompeta", n - 12, t, d * .85, 90), tec.nota("vibra", n, t, d * 1.4, 72)), hasta=l); redoble(z - .9, z - .02, 24, 90)


def s7():
    a, s, d, m, z = ini["s7"], dice("s7", "Sin") - .12, dice("s7", "dejando") - .1, dice("s7", "la") - .1, fin["s7"]; c = Comp(a, s, 4)
    for i, ch in enumerate((DM, BB, FA, CC)): arp(tec, "piano", ch, c, i, (0, 2, 3, 2, 1, 2, 3, 2), 66, tr=0); acorde(orq, "cuerdas", ch, c(i), c.L, 58 + 5 * i, (56, 96)); orq.nota("contra", ch[0] - 12, c(i), c.L * .95, 64); i > 1 and grada(c, i, -15, (3,), (0, 2.5))
    frase([(74, 3), (69, 1), (74, 2), (77, 2), (81, 3), (79, 1), (76, 4)], a, c.b, lambda n, t, d, p: orq.nota("chelo", n - 12, t, d, 88), hasta=s - .2)
    c = Comp(s, d, 2); sin.pon(almohada((38, 45, 50, 53), d - s + 1.2, .6, 1.2, 3, 71), s - .1, -6); golpe(s, 78)
    for i, ch in enumerate((DM, A7)): [orq.nota("pizz", n, c(i, q), .3, 66) for q in (0, 1.5, 3) for n in ch[:2]]; parches(c, i, ((0, 0), (2, 0)), -13); [tec.nota("piano", n, c(i), c.L, 60) for n in ch]
    c = Comp(d, m, 1); sin.pon(almohada((46, 53, 58, 62), m - d + 1, .4, 1., 4, 72), d, -7); [tec.nota("celesta", n, d + .25 * k, 1.4, 62) for k, n in enumerate((70, 74, 77, 82, 86))]; ant.pon(soplo(69, m - d - .3, "ocarina", 67, 4), d + .2, -13, -.2)
    c = Comp(m, z, 2)
    for i, ch in enumerate((FA, CC)): acorde(orq, "cuerdas", ch, c(i), c.L, 80 + 8 * i, (70, 112)); arp(tec, "marimba", ch, c, i, (0, 2, 3, 2, 5, 3, 2, 3), 78); orq.nota("contra", ch[0] - 12, c(i), c.L * .96, 78); parches(c, i, ((0, 0), (.75, 1), (1.5, 0), (2.5, 0), (3, 1)), -10)
    frase([(72, 1.5), (77, .5), (81, 2), (79, 2), (84, 2)], m, c.b, lambda n, t, d, p: orq.nota("violin", n, t, d, 92), hasta=z)


def s8():
    """Reflexión final: el tema completo, de un pedal casi inmóvil al conjunto con coro."""
    a, y, z = ini["s8"], dice("s8", "Y") - .12, fin["s8"]; t1 = dice("s8", "también") - .1; c = Comp(a, t1, 1); sin.pon(almohada((38, 45, 50, 57, 62), t1 - a + 1.4, .5, 1.2, 4, 81), a - .1, -5); [tec.nota("piano", n, a + k * c.b, c.b * 2.4, 66 + 3 * k) for k, n in enumerate((62, 69, 74, 77))]; orq.nota("tremolo", 57, a, t1 - a, 48); orq.expr("tremolo", a, t1, 40, 92)
    c = Comp(t1, y, 2)
    for i, ch in enumerate((BB, CC)): v = 76 + 10 * i; acorde(orq, "cuerdas", ch, c(i), c.L, v, (70, 110)); ostinato(orq, "chelo", ch, c, i, 76 + 8 * i); orq.nota("contra", ch[0] - 12, c(i), c.L * .96, v); grada(c, i, -12 + 2 * i, (1, 3) if i else (3,)); banda(c, i, 74 + 8 * i, 2, (3,), (0, 2.5))
    frase([(70, 1.5), (74, .5), (77, 2), (79, 1.5), (76, .5), (79, 2)], t1, c.b, lambda n, t, d, p: (orq.nota("corno", n - 12, t, d, 94), orq.nota("violin", n, t, d, 88)), hasta=y); redoble(y - .8, y - .02, 30, 102); golpe(y, 108); c = Comp(y, z, 2)
    for i, ch in enumerate((BB, CC)): v = 98 + 6 * i; acorde(orq, "cuerdas", ch, c(i), c.L, v, (92, 122)); acorde(orq, "coro", ch[1:], c(i), c.L, v - 6, (84, 118)); acorde(orq, "metales", ch[:3], c(i), c.L, v - 10, (80, 116)); orq.nota("contra", ch[0] - 12, c(i), c.L * .96, v); grada(c, i, -6); banda(c, i, 96 + 4 * i); bajo8(c, i, ch[0], 96); ostinato(orq, "chelo", ch, c, i, 92)
    frase([(74, 1.5), (77, .5), (82, 1), (81, 1), (79, 1), (81, 1), (84, 2)], y, c.b, lambda n, t, d, p: (orq.nota("trompeta", n - 12, t, d, 104), orq.nota("corno", n - 12, t, d, 104), orq.nota("violin", n, t, d, 104)), hasta=z); redoble(z - 1.5, z - .01, 40, 116, 33)


def cierre():
    t, T = ini["cierre"], TL["duracion"]; golpe(t, 116); ant.pon(huehuetl(52, 1.8, 2), t, 0); bat.nota("bat", CRASH2, t, 4, 98); [orq.nota("cuerdas", n, t, T - t, 104) for n in (50, 57, 62, 66, 69, 74)]; orq.expr("cuerdas", t + .5, T - .4, 118, 12); [orq.nota("coro", n, t, 3.4, 92) for n in (62, 66, 69)]; [orq.nota("metales", n, t, 2.2, 100) for n in (50, 57, 62)]; orq.expr("metales", t + .2, t + 2.2, 112, 24); orq.nota("trompeta", 74, t, 1.8, 98); orq.nota("contra", 38, t, 4., 96)
    sin.pon(almohada((38, 50, 57, 62, 66), T - t + .4, .2, 2.4, 3.6, 99), t, -5); [orq.nota("arpa", n, t + .8 + k * .09, 2.5, 72) for k, n in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]; e = Audio(); frase([(74, 1.5), (69, .5), (74, 1), (78, 1), (81, 3)], t + 1.5, .42, lambda n, t_, d, p: (e.pon(soplo(n, d * .95, "ocarina", p, int(t_ * 90)), t_, -10), tec.nota("vibra", n, t_, d * 2, 62))); ant.x += eco(e.x, .5, .42, 4, 2400)


if __name__ == "__main__":
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, cierre): f()
    PAN = dict(violin=46, cuerdas=64, tremolo=60, chelo=78, contra=82, corno=52, trompeta=74, trombon=78, metales=70, oboe=58, clarinete=68, flauta=56, arpa=36, pizz=74, kalimba=46, marimba=80, vibra=78, glock=40, celesta=44, nylon=88, piano=58, rhodes=50, timbal=70)
    ps = []; met = Midi(); met.ev = {k: orq.ev.pop(k) for k in ("corno", "trompeta", "trombon", "metales", "timbal", "coro") if k in orq.ev}
    for n, m, kit, rev in (("orquesta", orq, 0, 1), ("metales", met, 0, 1), ("teclas", tec, 0, 1), ("bajo", baj, 0, 0), ("bateria", bat, 0, 0)):
        m.guarda(D / f"{n}.mid", PAN, kit); ps.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-R", str(rev), "-C", "0", "-o", "synth.reverb.room-size=0.7", "-o", "synth.reverb.level=0.3", "-o", "synth.polyphony=512", "-T", "wav", "-O", "s24", "-F", str(D / f"{n}.wav"), SF, str(D / f"{n}.mid")]))
    sf.write(D / "antiguos.wav", ant.x, SR, subtype="FLOAT"); sf.write(D / "sintes.wav", sin.x, SR, subtype="FLOAT")
    assert not max(p.wait() for p in ps)
    for f in sorted(D.glob("*.wav")): x, _ = sf.read(f); print(f"{f.stem:10s} {len(x) / SR:6.1f} s  pico {np.abs(x).max():.2f}  RMS {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):.1f} dB")
