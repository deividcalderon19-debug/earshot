"""Partitura original del documental. Un tema de siete notas recorre las nueve escenas: piano y pulso electrónico al principio,
marimba y pizzicatos para la inteligencia artificial, celesta para el laboratorio, percusión de madera y parche para las redes
de intercambio, orquesta para Teotihuacán, guitarra para las comunidades, cuerdas graves para los riesgos y modo mayor al cerrar.
Los timbres de soplo, parche y madera son una evocación contemporánea, no una reconstrucción de música prehispánica.

La orquesta se ejecuta con FluidSynth (MuseScore General, licencia MIT); lo demás se sintetiza aquí.
Escribe audio-src/musica/{orquesta,teclas,antiguos,sintes}.wav     Uso: python tools/musica.py
"""
import json, re, subprocess
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy import signal

R = Path(__file__).resolve().parent.parent; D = R / "audio-src/musica"; D.mkdir(parents=True, exist_ok=True); SR = 48000
SF = next(p for p in ("/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "/usr/share/sounds/sf2/MuseScore_General_Full.sf2", "/usr/share/sounds/sf2/FluidR3_GM.sf2") if Path(p).exists())
TL = json.loads((R / "src/data/timeline.json").read_text()); ESC = {e["id"]: e for e in TL["escenas"]}; N = int((TL["duracion"] + 1) * SR); rng = np.random.default_rng(2050)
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


orq, tec = Midi(), Midi()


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


def eco(x, t, fb=.42, n=5, corte=3200):
    """Eco alternado izquierda-derecha."""
    y = x.copy(); z = x.mean(1, keepdims=True) * np.array([[1., .2]]); i = int(t * SR)
    for k in range(1, n + 1): z = filtra(z, corte, o=1)[:, ::-1]; q = np.zeros_like(x); q[i * k:] = z[: len(x) - i * k]; y += q * fb ** k
    return y


# ------------------------------------------------------------------ material
DM, BB, FA, CC, GM, AS, AM, EB = (50, 57, 62, 65, 69), (46, 53, 58, 62, 65), (41, 53, 57, 60, 65), (43, 52, 55, 60, 64), (43, 50, 58, 62, 67), (45, 52, 57, 62, 64), (45, 52, 57, 60, 64), (51, 55, 58, 63, 67)
DJ, GJ, BM, AJ = (50, 57, 62, 66, 69), (43, 50, 59, 62, 67), (47, 54, 59, 62, 66), (45, 52, 57, 61, 64)
T1 = [(69, 1.5), (74, .5), (76, 1), (77, 1), (76, 1.5), (72, .5), (74, 2)]; T2 = [(69, 1.5), (74, .5), (76, 1), (79, 1), (77, 1.5), (76, .5), (74, 1), (72, 1)]
TJ = [(69, 1.5), (74, .5), (76, 1), (78, 1), (76, 1.5), (73, .5), (74, 2)]; TK = [(69, 1.5), (74, .5), (76, 1), (81, 1), (79, 1.5), (78, .5), (76, 1), (74, 1)]
ini = {k: v["ini"] for k, v in ESC.items()}; fin = {k: v["fin"] for k, v in ESC.items()}


class Comp:
    """compases que llenan una escena; c(i, q) es el segundo del pulso q del compás i"""
    def __init__(s, e, n, p=4): s.a, s.z = ini[e], fin[e]; s.L = (s.z - s.a) / n; s.b = s.L / p; s.n = n
    def __call__(s, i, q=0.): return s.a + i * s.L + q * s.b
def acorde(m, ins, ch, t, d, v, ex=None):
    for n in ch: m.nota(ins, n, t, d, v)
    if ex: m.expr(ins, t, t + d, *ex)
def frase(m, ins, F, t, b, v, tr=0, liga=1.05, hasta=1e9):
    for n, d in F:
        if t >= hasta: break
        m.nota(ins, n + tr, t, d * b * liga, v); t += d * b
    return t
@memo
def gota(n, d=.5, br=3.): t = np.arange(int(d * SR)) / SR; f = f0(n); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * br * 3) + .22 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * br * 6)) * np.exp(-t / (d * .28)) * np.clip(t / .003, 0, 1) * np.clip((d - t) / .03, 0, 1) * .4
@memo
def vidrio(n, d=2.4): t = np.arange(int(d * SR)) / SR; f = f0(n); return sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t / c) for k, a, c in ((1, 1, .9), (2.756, .35, .35), (5.404, .14, .14))) * np.clip(t / .004, 0, 1) * np.clip((d - t) / .2, 0, 1) * .3
@memo
def pulso_g(k=0): t = np.arange(int(.5 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(44 + 60 * np.exp(-t / .03)) / SR) * np.exp(-t / .15) * np.clip(t / .003, 0, 1)
@memo
def aire(k=0, d=.07): r = np.random.default_rng(k); t = np.arange(int(d * 4 * SR)) / SR; return filtra(r.standard_normal(len(t)), [5200, 12000], "band") * np.exp(-t / d) * np.clip(t / .002, 0, 1) * .3
def sub(n, d, v=1.): t = np.arange(int(d * SR)) / SR; return v * np.sin(2 * np.pi * f0(n) * t) * np.clip(t / .6, 0, 1) * np.clip((d - t) / 1.2, 0, 1) * .35
def arpegio(P, c, i, ch, sub_=4, oct_=12, g=-17, pat=(0, 2, 3, 1, 4, 3, 2, 1), corto=.55, br=5., cae=.14):
    k = int(4 * sub_)
    for q in range(k): P.pon(sierra(ch[pat[q % len(pat)] % len(ch)] + oct_, c.b / sub_ * corto * 1.6, br, cae), c(i, q / sub_), g + (2.5 if q % sub_ == 0 else 0), .5 * np.sin(q * .9))
def redoble(t0, t1, n=34, v0=22, v1=84):
    for t in np.linspace(t0, t1, n, endpoint=False): orq.nota("timbal", 38, t, .3, v0 + (v1 - v0) * ((t - t0) / (t1 - t0)) ** 1.6)


def s1():
    c = Comp("s1", 8); sin.pon(almohada((38, 50, 57), 12., 2.4, 3., 2.6, 1), 0, -9); sin.pon(sub(26 + 12, 11), 0, -12); frase(tec, "piano", T1, .55, c.b, 58, 0, 1.5); frase(tec, "piano", T1, .55, c.b, 40, 12, 1.5)
    tmp = Audio()
    for i, ch in enumerate((DM, DM, BB, BB, GM, AS)):
        if i > 1: arpegio(tmp, c, i, ch, 2 if i < 4 else 4, 12, -21 + i * 1.1)
        if i > 2: acorde(orq, "cuerdas", ch[1:], c(i), c.L, 44 + 8 * i, (50 + 8 * i, 70 + 9 * i)); orq.nota("contra", ch[0] - 12, c(i), c.L, 54 + 6 * i)
        tec.nota("piano", ch[0], c(i), c.L * 1.3, 46); tec.nota("piano", ch[2], c(i, 1), c.L, 36)
    sin.x += eco(tmp.x, c.b * .75, .42, 5); t = 17.2; redoble(15.3, t); frase(orq, "chelo", T1, c(3), c.b, 74, -12)
    for n in (38, 45, 50, 57, 62, 65, 69): orq.nota("cuerdas", n, t, 4.4, 92)
    for ins, ch, v in (("corno", (50, 57, 62), 88), ("trombon", (38, 45), 78), ("coro", (62, 65, 69, 74), 70)): acorde(orq, ins, ch, t, 3.6, v, (108, 30))
    orq.nota("timbal", 38, t, 2.5, 104); ant.pon(huehuetl(52, 1.8), t, -3); sin.pon(almohada((26, 38, 50, 57, 62, 69), 5.2, .1, 3.8, 4.2, 4), t, -6); frase(orq, "violin", [(81, 2), (77, 1), (76, 1), (74, 3)], t + .1, .62, 74); [orq.nota("arpa", n, t + .35 + k * .07, 2, 62) for k, n in enumerate((50, 57, 62, 65, 69, 74, 77, 81, 86))]


def s2():
    c = Comp("s2", 12); tmp = Audio(); A = (DM, DM, BB, BB, FA, FA, CC, CC, GM, GM, BB, CC)
    for i, ch in enumerate(A):
        arpegio(tmp, c, i, ch, 4, 12, -21.5 + .35 * i, br=4 + .35 * i); [sin.pon(pulso_g(), c(i, q), -13 + .3 * i) for q in (0, 2)]; [sin.pon(aire(q), c(i, q + .5), -27, .4 * (-1) ** q) for q in range(4)] if i > 1 else None
        orq.nota("contra", ch[0] - (12 if ch[0] > 42 else 0), c(i), c.L * .98, 58 + 2 * i); sin.pon(almohada(ch[:4], c.L + 1.2, .8, 1.1, 2.6, 20 + i), c(i), -18)
        if i > 2: acorde(orq, "cuerdas", ch[1:4], c(i), c.L, 40 + 4 * i, (52 + 3 * i, 58 + 4 * i))
    sin.x += eco(tmp.x, c.b * .75, .40, 5); frase(orq, "chelo", T1, c(4), c.b, 82, -12); frase(orq, "chelo", T2, c(6), c.b, 82, -12); frase(orq, "corno", T1, c(8), c.b, 78, -12); frase(orq, "violin", T2, c(10), c.b, 92, 0, hasta=c.z - .2); frase(orq, "corno", T2, c(10), c.b, 88, -12, hasta=c.z - .2)
    for i in (10, 11): acorde(orq, "coro", A[i][1:], c(i), c.L, 66, (60, 92))
    redoble(c(9, 2), c(10), 20, 20, 70); orq.nota("timbal", 46, c(10), 2, 88); ant.pon(huehuetl(58, 1.5), c(10), -6)


def s3():
    c = Comp("s3", 12); A = (GM, DM, BB, AM, GM, DM, EB, AS, FA, CC, BB, CC); tmp = Audio()
    for i, ch in enumerate(A):
        calma = i >= 9; pat = (0, 2, 3, 1, 4, 3, 2, 3)
        for q in range(8):
            n = ch[pat[q]] + (12 if ch[pat[q]] < 58 else 0)
            tec.nota("marimba", n, c(i, q / 2), c.b * .45, (62 if q in (0, 3, 6) else 44) - 8 * calma); q in (0, 3, 6) and orq.nota("pizz", ch[0] if q else ch[0] - (12 if ch[0] > 48 else 0), c(i, q / 2), .3, 64)
            if not calma and q % 2: tmp.pon(gota(ch[pat[(q + 3) % 8]] + 24, .28), c(i, q / 2 + .25), -23, .6 * np.sin(q + i))
        [sin.pon(aire(q + 4, .03), c(i, q / 2), -29, .5 * (-1) ** q) for q in range(8)] if not calma else None; sin.pon(pulso_g(), c(i), -15); sin.pon(almohada(ch[1:4], c.L + 1.2, 1., 1.1, 2.0, 40 + i), c(i), -20)
        if i > 3: acorde(orq, "cuerdas", ch[1:4], c(i), c.L, 38 + (16 if calma else 2 * i), (48, 66 if calma else 56))
    sin.x += eco(tmp.x, c.b * .75, .45, 5); frase(orq, "clarinete", T1, c(4), c.b, 58, 0); frase(orq, "violin", T2, c(9), c.b, 72); frase(orq, "chelo", T1, c(9), c.b, 70, -12); [orq.nota("arpa", n, c(9) + k * .08, 2, 58) for k, n in enumerate((43, 50, 55, 60, 64, 67, 72, 76))]


def s4():
    c = Comp("s4", 12, 3); A = (DM, BB, GM, AS, DM, FA, BB, CC, GM, DM, BB, AS)
    for i, ch in enumerate(A):
        e = list(ch[1:]) + [ch[1] + 12, ch[2] + 12]
        for q in range(12):
            n = e[(q if q < 6 else 11 - q) % len(e)]; tec.nota("celesta" if q % 2 else "vibra", n + 12, c(i, q / 4), c.b * .7, 48 + (6 if q % 6 == 0 else 0) - (12 if i in (4, 5) else 0))
        sin.pon(almohada(ch, c.L + 1.6, 1.2, 1.5, 2.4, 60 + i), c(i), -15); sin.pon(sub(ch[0] - (12 if ch[0] > 44 else 0), c.L + .8), c(i), -16); i % 2 == 0 and sin.pon(vidrio(ch[3] + 24), c(i, 1.5), -21, .5 * (-1) ** (i // 2))
        if i > 1: acorde(orq, "cuerdas", ch[2:], c(i), c.L, 40 + 2 * i, (44, 60))
    f = lambda F: [(n, d * .75) for n, d in F]; frase(orq, "chelo", f(T1), c(2), c.b, 70, -12); frase(orq, "flauta", f(T1), c(6), c.b, 52, 0); frase(orq, "violin", f(T2), c(8), c.b, 64, 0); frase(orq, "chelo", f(T1), c(10), c.b, 72, -12, hasta=c.z - .2)


def s5():
    c = Comp("s5", 12); A = (DM, DM, GM, DM, BB, CC, DM, FA, BB, CC, GM, AS); ex = Audio()
    for i, ch in enumerate(A):
        v = min(1, .45 + i / 11)
        for q, n, a in ((0, 57, 1), (.75, 60, .7), (1.5, 57, .85), (2, 62, .7), (2.75, 60, .8), (3.5, 57, .65)): i > 0 and ant.pon(lengueta(n, .6, int(q * 4)), c(i, q), -19 + 8 * (a * v - .5), .35)
        for q, a in ((0, 1), (1.5, .6), (2.5, .8)): ant.pon(huehuetl(62 if q else 54, 1.2, int(q)), c(i, q), -17 + 7 * a * v, -.2)
        [ant.pon(semillas(q % 5), c(i, q / 2), -25 + (3 if q % 4 == 2 else 0), .5) for q in range(8)] if i > 1 else None
        for q in range(8): tec.nota("kalimba", ch[(0, 2, 4, 3, 1, 3, 4, 2)[q]] + 12, c(i, q / 2), c.b * .9, 44 + 2 * i)
        orq.nota("contra", ch[0] - (12 if ch[0] > 42 else 0), c(i), c.L * .95, 54 + 2 * i); sin.pon(almohada(ch[:3], c.L + 1., .8, 1., 2.2, 80 + i), c(i), -19)
        if i > 3: acorde(orq, "cuerdas", ch[1:], c(i), c.L, 38 + 4 * i, (46 + 2 * i, 56 + 4 * i))
    t = c(1); p = None
    for F, i, g in ((T1, 1, -15), (T1, 5, -15)):
        t = c(i)
        for n, d in F: ex.pon(soplo(n, d * c.b * .96, "flauta" if i > 1 else "ocarina", p, int(t * 31)), t, g, -.25); p = n; t += d * c.b
    ant.x += eco(ex.x, c.b * .75, .4, 4, 2600); frase(orq, "chelo", T1, c(5), c.b, 74, -12); frase(orq, "corno", T2, c(8), c.b, 78, -12); frase(orq, "violin", T1, c(10), c.b, 88, 0); frase(orq, "corno", T1, c(10), c.b, 84, -12); acorde(orq, "coro", GM[1:], c(10), c.L, 60, (56, 84)); acorde(orq, "coro", AS[1:], c(11), c.L, 60, (84, 50))


def s6():
    c = Comp("s6", 10); A = (DM, BB, FA, CC, GM, DM, BB, CC, DM, AS); tmp = Audio(); g = next(x["ini"] for x in TOM if x["id"] == "juego"); g1 = next(x["ini"] for x in TOM if x["id"] == "estudiantes")
    for i, ch in enumerate(A):
        alto = 5 <= i <= 7; arpegio(tmp, c, i, ch, 4, 12 if i % 2 else 24, -23 + 2 * alto, br=5); orq.nota("contra", ch[0] - (12 if ch[0] > 42 else 0), c(i), c.L * .97, 60 + 16 * alto); acorde(orq, "cuerdas", ch[1:], c(i), c.L, 46 + 6 * min(i, 6) - 14 * (i > 7), (54 + 5 * min(i, 7), 62 + 6 * min(i, 7)) if i < 8 else (70, 50)); sin.pon(almohada(ch, c.L + 1., .6, 1., 3.2, 100 + i), c(i), -17); [sin.pon(vidrio(n + 24, 1.6), c(i, q), -26, .6 * (-1) ** q) for q, n in enumerate(ch[1:4])]
        if alto: acorde(orq, "coro", ch[1:], c(i), c.L, 70, (80, 104)); acorde(orq, "corno", ch[1:3], c(i), c.L, 80); acorde(orq, "trombon", (ch[0], ch[1]), c(i), c.L, 70); [ant.pon(huehuetl(56, 1.4, int(q)), c(i, q), -12) for q in (0, 1.5, 2.5)]; orq.nota("timbal", 38 if i == 5 else 41, c(i), 1.4, 84)
    sin.x += eco(tmp.x, c.b * .75, .42, 5); redoble(c(4), c(5), 26, 20, 82); frase(orq, "chelo", T1, c(1), c.b, 72, -12); frase(orq, "violin", T1, c(5), c.b, 98); frase(orq, "violin", T1, c(5), c.b, 84, 12); frase(orq, "trompeta", T1, c(5), c.b, 66); [orq.nota("arpa", n, c(5) - .5 + k * .06, 2, 66) for k, n in enumerate((50, 53, 57, 62, 65, 69, 74, 77, 81))]
    # pulso de consola antigua durante el videojuego
    for k, n in enumerate((62, 69, 74, 77, 74, 69, 65, 69, 70, 74, 77, 82)):
        t = g + .1 + k * .145; m = np.arange(int(.12 * SR)) / SR
        if t < g1 - .1: sin.pon(signal.square(2 * np.pi * f0(n + 12) * m, .25) * np.exp(-m / .07) * .3, t, -19, .3 * (-1) ** k)


def s7():
    c = Comp("s7", 9); A = (FA, CC, DM, BB, FA, CC, GM, DM, BB)
    for i, ch in enumerate(A):
        for q, k in enumerate((0, 2, 3, 4, 1, 3, 4, 2)): tec.nota("nylon", ch[k] + (12 if k == 0 and ch[0] < 43 else 0), c(i, q / 2) + (.012 if q else 0), c.b * 1.6, 64 if q in (0, 4) else 50)
        acorde(orq, "cuerdas", ch[1:4], c(i), c.L, 38 + 2 * i, (44, 58)); orq.nota("contra", ch[0] - (12 if ch[0] > 44 else 0), c(i), c.L * .95, 48); sin.pon(almohada(ch[1:4], c.L + 1., 1., 1., 1.6, 120 + i), c(i), -23); i > 1 and [ant.pon(semillas(q), c(i, q + .5), -28, .4) for q in range(4)]
    frase(orq, "oboe", [(72, 1.5), (74, .5), (76, 1), (77, 1), (79, 1.5), (76, .5), (72, 2)], c(1), c.b, 62); frase(orq, "clarinete", T1, c(3), c.b, 60); frase(orq, "violin", T2, c(5), c.b, 66); frase(orq, "chelo", T1, c(7), c.b, 72, -12)


def s8():
    c = Comp("s8", 10); A = (DM, DM, EB, DM, GM, DM, EB, AM, BB, CC)
    for i, ch in enumerate(A):
        luz = i >= 8; orq.nota("contra", ch[0] - 12, c(i), c.L, 64); sin.pon(sub(ch[0] - 12 + (12 if ch[0] < 44 else 0), c.L + 1.), c(i), -12); sin.pon(almohada((ch[0], ch[1], ch[2] + (1 if i in (2, 6) else 0)), c.L + 1.6, 1.4, 1.5, 1.8, 140 + i), c(i), -14)
        if not luz: acorde(orq, "tremolo", ch[1:4], c(i), c.L, 44 + 2 * i, (40, 66) if i % 2 == 0 else (66, 44)); orq.nota("timbal", 38, c(i), 1.4, 46); ant.pon(huehuetl(48, 1.6, 3), c(i), -15); tec.nota("piano", ch[4] + 12, c(i, 2), c.L, 44); tec.nota("piano", ch[0], c(i), c.L * 1.4, 50)
        else: acorde(orq, "cuerdas", ch[1:], c(i), c.L, 62, (52, 84)); [tec.nota("piano", ch[k] + 12, c(i, q / 2), c.b, 50) for q, k in enumerate((0, 2, 3, 4, 3, 4, 2, 3))]
    ex = Audio(); t = c(4, 1); p = None
    for n, d in ((69, 2), (72, 1), (70, 1.5), (69, .5), (65, 1.5), (67, .5), (69, 3)): ex.pon(soplo(n, d * c.b * .95, "ocarina", p, int(t * 17)), t, -14, .2); p = n; t += d * c.b
    ant.x += eco(ex.x, .62, .48, 5, 2200); frase(orq, "chelo", [(50, 3), (51, 1), (50, 4)], c(0), c.b, 74); frase(orq, "corno", T1, c(8), c.b, 66, -12, hasta=c.z - .2)


def s9():
    c = Comp("s9", 7); A = (DJ, GJ, BM, GJ, DJ, GJ, AJ); tmp = Audio()
    for i, ch in enumerate(A):
        acorde(orq, "cuerdas", ch[1:], c(i), c.L, 46 + 8 * i, (50 + 6 * i, 62 + 9 * i)); orq.nota("contra", ch[0] - (12 if ch[0] > 42 else 0), c(i), c.L, 56 + 6 * i); sin.pon(almohada(ch, c.L + 1.2, .8, 1.1, 2.6, 160 + i), c(i), -16); [tec.nota("piano", ch[k] + 12, c(i, q / 2), c.b * 1.2, 44 + 4 * i) for q, k in enumerate((0, 2, 3, 4, 1, 3, 4, 2))]
        if i > 2: arpegio(tmp, c, i, ch, 4, 24, -27 + i); acorde(orq, "corno", ch[1:3], c(i), c.L, 58 + 5 * i)
        if i > 3: acorde(orq, "coro", ch[1:], c(i), c.L, 56 + 5 * i, (56, 96)); [ant.pon(huehuetl(56, 1.3, int(q)), c(i, q), -19 + i) for q in (0, 1.5, 2.5)]
    sin.x += eco(tmp.x, c.b * .75, .4, 4); frase(tec, "piano", TJ, c(0), c.b, 70, 0, 1.4); frase(orq, "chelo", TJ, c(2), c.b, 84, -12); frase(orq, "violin", TJ, c(4), c.b, 98); frase(orq, "corno", TJ, c(4), c.b, 84, -12); frase(orq, "violin", [(76, 1), (78, 1), (79, 1), (81, 1)], c(6), c.b, 104)
    t = c.z + .28; T = TL["duracion"]; redoble(c(6), t, 30, 26, 100)
    for n in (38, 50, 57, 62, 66, 69, 74): orq.nota("cuerdas", n, t, T - t - .6, 98)
    orq.expr("cuerdas", t, t + 5.4, 118, 14); acorde(orq, "corno", (50, 57, 62, 66), t, 3.6, 96, (112, 20)); acorde(orq, "coro", (62, 66, 69, 74), t, 4.4, 78, (100, 12)); acorde(orq, "trombon", (38, 45, 50), t, 3., 84, (100, 20)); orq.nota("contra", 38, t, 4.6, 92); orq.nota("timbal", 38, t, 3, 112); ant.pon(huehuetl(50, 2.), t, -2)
    sin.pon(almohada((26, 38, 50, 57, 62, 64, 69), T - t + .5, .15, 4.2, 3.4, 199), t, -7); [orq.nota("arpa", n, t + .3 + k * .085, 2.6, 66) for k, n in enumerate((50, 57, 62, 66, 69, 74, 78, 81, 86))]
    ex = Audio(); t += 1.7; p = None
    for n, d in ((69, 1.5), (74, .5), (76, 1), (78, 3)): ex.pon(soplo(n, d * .52, "ocarina", p, int(t * 13)), t, -13); tec.nota("vibra", n + 12, t, d, 54); p = n; t += d * .52
    ant.x += eco(ex.x, .5, .45, 4, 2400)


TOM = json.loads((R / "src/data/tomas.json").read_text())
if __name__ == "__main__":
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9): f()
    PAN = dict(violin=46, cuerdas=64, tremolo=60, chelo=78, contra=82, corno=52, trompeta=74, trombon=78, oboe=58, clarinete=68, flauta=56, arpa=36, pizz=74, kalimba=46, marimba=80, vibra=78, celesta=44, nylon=70, piano=58, timbal=70); ps = []
    for n, m, rev in (("orquesta", orq, 1), ("teclas", tec, 1)):
        m.guarda(D / f"{n}.mid", PAN); ps.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-R", str(rev), "-C", "0", "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.level=0.35", "-o", "synth.polyphony=512", "-T", "wav", "-O", "s24", "-F", str(D / f"{n}.wav"), SF, str(D / f"{n}.mid")]))
    sf.write(D / "antiguos.wav", ant.x, SR, subtype="FLOAT"); sf.write(D / "sintes.wav", sin.x, SR, subtype="FLOAT"); assert not max(p.wait() for p in ps)
    for f in sorted(D.glob("*.wav")): x, _ = sf.read(f); print(f"{f.stem:10s} {len(x) / SR:6.1f} s  pico {np.abs(x).max():.2f}  RMS {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):.1f} dB")
