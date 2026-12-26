"""Partitura original del reel. Evoluciona con la narración: evocación con percusión y aerófonos, orquesta, electrónica,
rock progresivo en 7/8, metal y cierre ambiental. Un solo motivo de cinco notas recorre todas las secciones.
No cita obras de los artistas mencionados y la parte inicial no reconstruye música prehispánica: es una evocación.

La orquesta, el bajo y la batería se ejecutan con FluidSynth (MuseScore General, licencia MIT); los aerófonos, los tambores
de madera y parche, los sintetizadores y las guitarras se sintetizan aquí mismo.
Escribe audio-src/musica/{orquesta,teclas,bajo,bateria,antiguos,sintes,guitarras}.wav     Uso: python tools/musica.py
"""
import json, re, subprocess
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy import signal

R = Path(__file__).resolve().parent.parent; D = R / "audio-src/musica"; D.mkdir(parents=True, exist_ok=True); SR = 48000
SF = next(p for p in ("/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "/usr/share/sounds/sf2/MuseScore_General_Full.sf2", "/usr/share/sounds/sf2/FluidR3_GM.sf2") if Path(p).exists())
TL = json.loads((R / "src/data/timeline.json").read_text()); ESC = {e["id"]: e for e in TL["escenas"]}; N = int((TL["duracion"] + 1) * SR); rng = np.random.default_rng(1968)
I = dict(piano=0, clave=6, vibra=11, marimba=12, campana=14, organo=16, organo_r=18, violin=40, chelo=42, contra=43, tremolo=44, pizz=45, arpa=46, timbal=47, cuerdas=48, coro=52, trompeta=56, trombon=57, corno=60, metales=61, oboe=68, fagot=70, clarinete=71, flauta=73, pad=89, kalimba=108, bajo=33, pua=34, limpia=27)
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


orq, baj, bat = Midi(), Midi(), Midi()


class Audio:
    def __init__(s): s.x = np.zeros((N, 2))
    def pon(s, y, t, g=0., pan=0.):
        i = int(round(t * SR)); y = np.asarray(y); a = (pan + 1) * np.pi / 4; y = np.stack([y * np.cos(a), y * np.sin(a)], 1) * 1.414 if y.ndim == 1 else y
        if i < 0: y, i = y[-i:], 0
        j = min(N, i + len(y)); s.x[i:j] += y[: j - i] * db(g)


ant, sin, gui = Audio(), Audio(), Audio()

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


# ------------------------------------------------------------------ guitarras
def cuerda(n, d, mute=False, sem=0, brillo=.5):
    """Karplus-Strong afinado por remuestreo; `mute` simula el apagado con la palma."""
    r = np.random.default_rng(sem); f = f0(n) * (1 + r.normal(0, .0007)); P = SR / f; M = int(P - .5); L = int((d + .05) * SR * 1.02) + M; x = np.zeros(L); ex = r.uniform(-1, 1, M); ex = signal.lfilter([1 - brillo * .5, brillo * .5], [1], ex); pk = int(M * .13) or 1; ex = ex - np.roll(ex, pk) * .8; x[:M] = ex
    g = .986 if mute else .9975; a = np.zeros(M + 2); a[0] = 1; a[M] = -g * .5; a[M + 1] = -g * .5; y = signal.lfilter([1], a, x); q = (M + .5) / P; y = np.interp(np.arange(int(len(y) / q)) * q, np.arange(len(y)), y)[: int((d + .05) * SR)]; t = np.arange(len(y)) / SR
    if mute: y = filtra(y, 1500, o=1) * np.exp(-t / .13) * 1.5
    return y * np.clip((d + .05 - t) / .02, 0, 1)


class Guitarra:
    """Una toma: suma de cuerdas limpias que después entra completa al amplificador."""
    def __init__(s, sem): s.x = np.zeros(N); s.r = np.random.default_rng(sem); s.k = sem * 1000
    def toca(s, ns, t, d, mute=False, v=1., brillo=.6):
        t = max(0, t + s.r.normal(0, .0035))
        for j, n in enumerate(ns):
            s.k += 1; y = cuerda(n, d, mute, s.k, brillo) * v * s.r.uniform(.92, 1.05); i = int((t + j * .004) * SR); e = min(N, i + len(y)); s.x[i:e] += y[: e - i]


def gabinete():
    """Respuesta sintética de una bocina de 12 pulgadas: resonancia grave, presencia y caída por encima de 5 kHz."""
    f = np.linspace(0, SR / 2, 4097); H = (f / 95) ** 2 / (1 + (f / 95) ** 2) / np.sqrt(1 + (f / 4700) ** 10); H *= 1 + 1.1 * np.exp(-((f - 125) / 45) ** 2) - .42 * np.exp(-((f - 430) / 170) ** 2) + .95 * np.exp(-((f - 2600) / 800) ** 2) - .3 * np.exp(-((f - 3700) / 260) ** 2); h = np.fft.irfft(H); return (np.roll(h, 256) * np.r_[signal.windows.hann(1024), np.zeros(len(h) - 1024)])[:1024]


def ampli(x, gan, grave=80., medio=1.4):
    y = filtra(x, grave, "high", 2); y = y + medio * filtra(y, [500, 1500], "band", 1); y = signal.resample_poly(y * gan, 4, 1); y = np.tanh(y + .12) - np.tanh(.12); z = signal.sosfilt(signal.butter(1, 260, "high", fs=SR * 4, output="sos"), y); y = np.tanh(1.9 * (.55 * y + .75 * z)); y = signal.resample_poly(y, 1, 4); return signal.fftconvolve(y, gabinete())[: len(x)]


# ------------------------------------------------------------------ ayudas de composición
class Comp:
    """Compás regular entre t0 y t1."""
    def __init__(s, t0, t1, n, k=4): s.t0, s.n, s.k = t0, n, k; s.L = (t1 - t0) / n; s.b = s.L / k
    def __call__(s, c, q=0.): return s.t0 + c * s.L + q * s.b


BOMBO, CAJA, ARO, HH, HHO, RIDE, CRASH, CRASH2, TOM = 36, 38, 37, 42, 46, 51, 49, 57, (50, 47, 45, 43, 41)
ini = {k: e["ini"] for k, e in ESC.items()}; fin = {k: e["fin"] for k, e in ESC.items()}
# motivo: cinco notas sobre re menor pentatónico (re fa sol la do), en tiempos
MOTIVO = [(69, 1.5), (72, .5), (67, 1), (65, 1), (62, 2), (0, 2)]
RESP = [(65, 1), (67, .5), (69, .5), (74, 2), (72, 1), (69, 1), (67, 2)]
LARGO = [(62, 2), (69, 2), (72, 1), (69, 1), (67, 2), (65, 2), (67, 1), (69, 1), (74, 3), (72, 1), (69, 2), (67, 1), (65, 1), (64, 2), (62, 6)]


def frase(ns, t, b, f, tr=0, hasta=1e9):
    pre = None
    for n, d in ns:
        if t >= hasta - .05: break
        if n: f(n + tr, t, min(d * b, hasta - t), pre); pre = n + tr
        t += d * b


def acorde(ins, ns, t, d, v, e=(70, 108)):
    for n in ns: orq.nota(ins, n, t - .03, d + .06, v)
    orq.expr(ins, t, t + d * .5, *e); orq.expr(ins, t + d * .52, t + d, e[1], e[0])


g1, g2, lead, limp = Guitarra(1), Guitarra(2), Guitarra(3), Guitarra(4)
oc = lambda g=-9, pan=.15, tipo="ocarina": (lambda n, t, d, p: ant.pon(soplo(n, d * .96, tipo, p, int(t * 100)), t, g, pan))
QUINTA = lambda n: (n, n + 7, n + 12)


def s1():
    si, el, la, ha = dice("s1", "sinfónica") - .12, dice("s1", "el") - .08, dice("s1", "la", 3) - .08, dice("s1", "hasta") - .06; f = fin["s1"]
    # evocación: parche, madera y ocarina
    for t, g, k in ((.05, -3, 0), (.95, -9, 1), (1.25, -7, 0), (2.15, -6, 1), (2.45, -8, 0), (3.05, -5, 0), (3.35, -7, 1), (3.65, -5, 0), (3.95, -4, 1), (4.12, -3, 0), (4.28, -2, 1)): ant.pon(huehuetl(74 if k == 0 else 98, k=k), t, g)
    for i in range(14): ant.pon(lengueta((62, 57)[(i * 3 % 4) // 2], k=i % 3), 1.25 + i * .3 * (1 if i < 7 else .82) + (0 if i < 7 else .4), -13 + i * .3, .25 - .5 * (i % 2))
    frase([(69, 1.2), (72, .4), (67, .7), (62, 1.4)], .55, .72, oc(-7, .1)); sin.pon(almohada((38, 45, 50), 5.4, 1.6, .5, 3., 1), 0, -7)
    # orquesta
    b = (el - si) / 4; [orq.nota("timbal", 38, si - .45 + k * .055, .06, 40 + k * 7, .002) for k in range(8)]; orq.nota("timbal", 38, si, 1, 118); bat.nota("bat", CRASH2, si, 1.2, 84)
    for ins, ns, v in (("cuerdas", (50, 57, 62, 65, 69), 116), ("metales", (50, 57, 62), 108), ("contra", (38,), 112)): [orq.nota(ins, n, si, el - si, v) for n in ns]
    [orq.nota(i, n + o, si + q * b, b * .9, 116) for i, o in (("corno", 0), ("trompeta", 0), ("violin", 12)) for n, q in ((69, 0), (72, 1), (74, 2), (77, 3))]
    # progresivo: órgano, bajo y guitarra en siete
    b = (la - el) / 7
    for q, n in enumerate((50, 53, 55, 57, 60, 57, 55)): baj.nota("pua", n - 12, el + q * b, b * .9, 116); lead.toca((n + 12,), el + q * b, b, v=.8); orq.nota("organo_r", n + 12, el + q * b, b * .95, 92)
    [bat.nota("bat", x, el + q * b, .2, 112) for q in (0, 3, 5) for x in (BOMBO,)]; [bat.nota("bat", CAJA, el + q * b, .2, 112) for q in (2, 6)]; [bat.nota("bat", RIDE, el + q * b, .2, 84) for q in range(7)]
    # electrónica
    b = (ha - la) / 8
    for q in range(8): sin.pon(sierra((50, 62, 57, 65, 62, 69, 74, 77)[q], b * .9, 7 + q, .2), la + q * b, -5)
    [sin.pon(bombo_e(), la + q * b, -2) for q in (0, 2.67, 5.33)]; [sin.pon(plato_e(q), la + (q + .5) * b, -12) for q in range(8)]; sin.pon(sierra(38, ha - la, 5., 1.), la, -5)
    # metal
    b = (f - ha) / 8
    for g in (g1, g2): [g.toca(QUINTA(38), ha + q * b, b * (1.0 if m else 1.9), m) for q, m in ((0, 0), (2, 1), (2.5, 1), (3, 1), (3.5, 1), (6, 0))]; [g.toca(QUINTA(n), ha + q * b, b * .95) for n, q in ((41, 4), (39, 5))]
    [baj.nota("pua", n - 12 if n > 40 else 26, ha + q * b, b, 120) for n, q in ((38, 0), (38, 2), (38, 3), (41, 4), (39, 5), (38, 6))]; bat.nota("bat", CRASH, ha, 1.5, 122); [bat.nota("bat", BOMBO, ha + q * b / 2, .1, 116, .002) for q in range(12)]; [bat.nota("bat", CAJA, ha + q * b, .2, 122) for q in (2, 4, 6)]; bat.nota("bat", CRASH2, ha + 6 * b, 1.5, 118)


def s2():
    a, z = ini["s2"], fin["s2"]; c = Comp(a, z, 8); en = dice("s2", "Entre") - .15; sin.pon(almohada((38, 45, 50, 57), z - a + 1.4, 2., 1.8, 2.4, 2), a - .3, -14); ant.pon(huehuetl(55, 1.6), a, -1)
    for i in range(8):
        t = c(i); f = t > en - 1; q0 = -6 if f else 0
        for q, g, k in ((0, -5, 0), (1.5, -10, 1), (2, -8, 0), (2.75, -12, 1), (3.5, -10, 1)): i and ant.pon(huehuetl(74 if not k else 98, k=k), c(i, q) + rng.normal(0, .004), g + q0, -.1 + .2 * k)
        for q, n in ((0, 62), (.75, 57), (1.5, 62), (2, 62), (2.5, 57), (3.25, 62), (3.75, 57)): ant.pon(lengueta(n, k=int(q * 4) % 3), c(i, q) + rng.normal(0, .004), -15 + q0 + (2 if q == 0 else 0), .35)
        for q in range(8): ant.pon(semillas(q % 4), c(i, q / 2), -22 + q0 + (3 if q % 2 else 0), -.4)
    frase(MOTIVO + RESP, c(1), c.b, oc(-8, .1), hasta=en); frase([(57, 3), (62, 3), (60, 2), (57, 4)], c(3), c.b, oc(-15, -.35, "flauta"), hasta=en)
    # la rueda: cada instrumento suena cuando se nombra
    h, t, o, f, k, r = (dice("s2", w) for w in ("huéhuetls", "teponaztlis", "ocarinas", "flautas", "cascabeles", "trompetas"))
    [ant.pon(huehuetl(74 if g > -4 else 98, k=j), h - .1 + d, g) for j, (d, g) in enumerate(((0, 0), (.24, -5), (.42, -2)))]; [ant.pon(lengueta(n, k=j), t - .1 + d, -4, .1) for j, (d, n) in enumerate(((0, 62), (.16, 57), (.30, 62), (.46, 62), (.62, 57)))]
    frase([(74, 1), (77, 1), (72, 2)], o - .08, .17, oc(-6, 0)); frase([(69, 1), (72, 1), (74, 2)], f - .08, .16, oc(-5, .1, "flauta")); [ant.pon(cascabel(j), k - .1 + j * .15, -1, -.3 + .2 * j) for j in range(4)]; ant.pon(soplo(50, 1.5, "caracol", None, 5), r - .05, -1); ant.pon(soplo(57, 1.1, "caracol", None, 6), r + .35, -8, .3)


def s3():
    a, z = ini["s3"], fin["s3"]; c = Comp(a, z, 8); pe, de = dice("s3", "permiten"), dice("s3", "desconocemos"); ac = [(50, 57, 62, 65), (46, 53, 62, 65), (48, 55, 64, 67), (50, 57, 62, 69)]
    for i in range(4): sin.pon(almohada(ac[i], c.L * 1.5 + 1.6, .9, 1.5, 4., 30 + i), c(i * 1.45), -8); orq.nota("contra", ac[i][0] - 12, c(i * 1.45), c.L * 1.4, 60)
    for i in range(6):
        for q, n in enumerate((62, 69, 74, 69, 65, 69, 72, 69)):
            t = c(i, q / 2)
            if t < de - .2: orq.nota("kalimba", n + 12, t, 1, 62 - 14 * (q % 2)); i > 1 and orq.nota("marimba", n - 12, t, .6, 56) if q % 2 == 0 else None
            if t > pe and t < de - .2 and q % 2 == 0: sin.pon(sierra(n + 24, .10, 2.5, .1), t + c.b / 4, -22, .4 - .2 * (q % 4))
        c(i) < de - .5 and ant.pon(huehuetl(74), c(i), -11)
    frase(MOTIVO, c(2), c.b, oc(-11, -.1), hasta=c(4)); frase(RESP, c(4), c.b, oc(-10, .1), hasta=de - .1)
    # «desconocemos»: la melodía se interrumpe y queda una sola nota, sin contorno
    ant.pon(soplo(69, 1.6, "ocarina", None, 77), de, -9); ant.pon(soplo(69, 2.2, "flauta", None, 78), de + 2.2, -14, .2); sin.pon(almohada((38, 45, 57), z - de + 1.2, .8, 1.4, 2.4, 39), de - .3, -8); ant.pon(huehuetl(55, 1.6), de, -5)


def s4():
    a, z = ini["s4"], fin["s4"]; c = Comp(a, z, 8); P = [(50, 57, 62, 65), (46, 53, 62, 65), (43, 55, 62, 70), (45, 57, 61, 64), (50, 57, 62, 65), (48, 55, 64, 67), (46, 58, 62, 65), (48, 55, 64, 72)]
    for i, ch in enumerate(P):
        v = 66 + i * 6; acorde("cuerdas", ch, c(i), c.L, v, (72, 96 + 3 * i)); orq.nota("contra", ch[0] - 12, c(i), c.L * .97, v + 6)
        for q in range(8): orq.nota("pizz" if i < 2 else "chelo", ch[0] + (0, 7, 12, 7, 0, 7, 12, 14)[q] - (0 if ch[0] < 48 else 0), c(i, q / 2), c.b * .42, 60 + 4 * i + (10 if q % 4 == 0 else 0))
        if i >= 2: [orq.nota("timbal", 38 if i != 3 else 45, c(i, q), .5, 58 + 6 * i) for q in ((0, 2.5, 3) if i < 6 else (0, 1.5, 2, 3, 3.5))]
        if i >= 4: acorde("metales", [n for n in ch[:3]], c(i), c.L, 60 + 6 * i, (70, 112)); acorde("coro", ch[1:], c(i), c.L, 62 + 4 * i)
    m = LARGO; frase(m, c(0), c.b, lambda n, t, d, p: orq.nota("clarinete", n, t, d, 74), hasta=c(2)); frase(m, c(2), c.b, lambda n, t, d, p: orq.nota("corno", n - (0 if n < 70 else 0), t, d * 1.02, 94)); frase(m, c(4), c.b, lambda n, t, d, p: (orq.nota("violin", n + 12, t, d * 1.02, 98), orq.nota("trompeta", n, t, d, 82)), hasta=z)
    frase([(69, 3), (67, 1), (65, 2), (62, 2)], c(2), c.b, lambda n, t, d, p: orq.nota("oboe", n + 5, t, d, 66)); [orq.nota("arpa", n, c(4) - .5 + k * .07, 1.5, 70) for k, n in enumerate((50, 57, 62, 65, 69, 74, 77, 81))]
    [orq.nota("timbal", 38, c(4) - .8 + k * .065, .07, 34 + k * 6, .002) for k in range(12)]; bat.nota("bat", CRASH2, c(4), 3, 88); bat.nota("bat", CRASH, c(6), 3, 78); [orq.nota("timbal", 36, c(7, 2) + k * .06, .07, 44 + k * 4, .002) for k in range(16)]


def s5():
    a, z = ini["s5"], fin["s5"]; c = Comp(a, z, 9); P = [(50, 57, 65), (50, 57, 65), (46, 53, 62), (48, 55, 64), (50, 57, 65), (41, 53, 60), (43, 55, 62), (46, 53, 62), (48, 55, 64)]; gu = dice("s5", "guitarras")
    tmp = Audio()
    for i, ch in enumerate(P):
        sin.pon(almohada((*ch, ch[2] + 7), c.L + 1.4, .5, 1.2, 6. + i * .4, 50 + i), c(i) - .15, -11); sec = (0, 12, 7, 19, 12, 24, 15, 19, 0, 12, 19, 7, 24, 12, 19, 15) if i % 2 == 0 else (0, 7, 12, 19, 24, 19, 12, 7, 0, 12, 7, 19, 24, 27, 24, 19)
        for q, s in enumerate(sec):
            n = ch[0] + s + (12 if ch[0] < 47 else 0); n += -1 if (s in (15, 27) and (n % 12) not in (0, 2, 4, 5, 7, 9, 10)) else 0; n += 1 if (n % 12) in (8, 1, 6) else 0; tmp.pon(sierra(n, c.b * .22, 4 + 5 * min(1, i / 5) + 2.5 * np.sin(q / 16 * 6.28 + i), .16), c(i, q / 4), -4 + (1.5 if q % 4 == 0 else 0))
        for q in (0, .75, 1.5, 2.5, 3) if i > 0 else (0,): sin.pon(sierra(ch[0] - 12, c.b * (.5 if i else 3.6), 4.5, .3, 18), c(i, q), -6)
        if i > 0: [sin.pon(bombo_e(), c(i, q), -4) for q in range(4)]; [sin.pon(plato_e(q), c(i, q + .5), -15) for q in range(4)]
        if i > 1: [sin.pon(palma_e(q), c(i, q), -9) for q in (1, 3)]; [ant.pon(lengueta(n, k=1), c(i, q), -14, -.4) for q, n in ((.75, 62), (1.75, 57), (2.25, 62), (3.5, 57))]; [ant.pon(huehuetl(74 if k else 98, k=k), c(i, q), -13) for q, k in ((1.5, 0), (3.25, 1))]
    sin.x += eco(tmp.x, c.b * .75, .40, 5)
    e = Audio(); f = lambda n, t, d, p: e.pon(soplo(n, d * .95, "ocarina", p, int(t * 90)), t, -9); frase(MOTIVO + RESP, c(1), c.b, f, hasta=c(4.2)); frase([(74, 3), (72, 1), (69, 4), (67, 2), (69, 2)], c(6), c.b, f, hasta=z); ant.x += eco(e.x, c.b * .75, .5, 4, 2400)
    # entran bajo eléctrico, batería y guitarra al nombrar las guitarras
    for i in range(4, 9):
        ch = P[i]; [baj.nota("bajo", ch[0] - 12 + (0, 0, 12, 7, 0, 10)[k], c(i, q), c.b * .45, 92) for k, q in enumerate((0, .75, 1.5, 2, 2.5, 3.5))]; [bat.nota("bat", CAJA, c(i, q), .2, 92) for q in (1, 3)]; [bat.nota("bat", RIDE, c(i, q / 2), .2, 58 + 12 * (q % 2 == 0)) for q in range(8)]; [bat.nota("bat", BOMBO, c(i, q), .2, 92) for q in (0, 1.75, 2.5)]
        [limp.toca((n + 12,), c(i, k / 2), c.b * 1.4, v=.7) for k, n in enumerate((ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[2], ch[1]))]
    bat.nota("bat", CRASH, c(4), 2, 82); frase([(62, .5), (65, .5), (67, 1), (69, 2), (72, .5), (69, .5), (67, 1), (65, 1), (67, 1), (69, 3), (67, .5), (65, .5), (62, 4)], gu, c.b, lambda n, t, d, p: lead.toca((n,), t, d, v=.95), hasta=c(8))
    [bat.nota("bat", TOM[k // 2], c(8, 2) + k * c.b / 4, .2, 76 + 5 * k) for k in range(8)]


def s6():
    a, z = ini["s6"], fin["s6"]; c = Comp(a, z, 10, 7); P = [50, 50, 53, 48, 50, 50, 46, 48, 50, 48]; ob = dice("s6", "objetos")
    rif = [(0, 0), (1, 0), (2, 3), (3, 5), (4, 7), (5, 5), (6, 3)]
    for i, r in enumerate(P):
        for q, s in rif: baj.nota("pua", r - 12 + s - (12 if r - 12 + s > 45 else 0), c(i, q), c.b * .9, 104 + (8 if q in (0, 4) else 0))
        for q, s in enumerate((0, 7, 12, 15, 12, 7, 10)): n = r + 12 + s; n += 1 if n % 12 in (1, 6, 8, 3) else 0; limp.toca((n,), c(i, q), c.b * 1.8, v=.75); ant.pon(lengueta((62, 57)[q in (1, 3, 6)], k=q % 3), c(i, q), -13 + (2 if q == 0 else 0), -.35)
        [ant.pon(huehuetl(74 if q in (0, 4) else 98, k=int(q in (0, 4))), c(i, q), -9) for q in (0, 3, 4, 6)]; [ant.pon(semillas(q % 4), c(i, q / 2), -23 + 3 * (q % 2), .4) for q in range(14)]
        tr = (r, r + 7, r + 12, r + (15 if r % 12 in (2,) else 16)); [orq.nota("organo_r", n, c(i), c.L * .98, 58 + 3 * i) for n in tr]
        if i > 1: [bat.nota("bat", BOMBO, c(i, q), .2, 98) for q in ((0, 3, 4.5) if i % 2 else (0, 2.5, 4))]; [bat.nota("bat", CAJA, c(i, q), .2, 100) for q in (2, 5)]; [bat.nota("bat", RIDE, c(i, q), .2, 74 if q % 2 == 0 else 58) for q in range(7)]
        if c(i) > ob - .3: [g.toca(QUINTA(r - 12 if r - 12 >= 38 else r), c(i, q), c.b * d) for g in (g1, g2) for q, d in ((0, 3.9), (4, 2.9))]; bat.nota("bat", CRASH, c(i), 1.5, 96)
    bat.nota("bat", CRASH, c(2), 1.5, 88); frase([(69, 3), (72, 2), (67, 2), (65, 4), (67, 3), (69, 7)], c(2), c.b, oc(-9, .1, "flauta")); frase([(74, 3), (72, 1), (69, 3), (67, 4), (65, 3), (67, 3), (69, 4), (72, 4), (74, 10)], c(6), c.b, lambda n, t, d, p: lead.toca((n - 12,), t, d, v=.95), hasta=z)
    [bat.nota("bat", TOM[min(4, k // 2)], c(9, 3) + k * c.b * .5, .2, 92 + 4 * k) for k in range(8)]


def s7():
    a, im, z = ini["s7"], dice("s7", "imaginarios"), fin["s7"]; c = Comp(a, im, 11)
    # riff en re grave: (tiempo, nota, duración, apagada)
    A = [(0, 38, .5, 0), (.5, 38, .25, 1), (.75, 38, .25, 1), (1, 38, .25, 1), (1.25, 38, .25, 1), (1.5, 41, .5, 0), (2, 38, .25, 1), (2.25, 38, .25, 1), (2.5, 43, .5, 0), (3, 38, .25, 1), (3.25, 38, .25, 1), (3.5, 41, .25, 0), (3.75, 39, .25, 0)]
    B = [(0, 38, .25, 1), (.25, 38, .25, 1), (.5, 45, .5, 0), (1, 38, .25, 1), (1.25, 38, .25, 1), (1.5, 44, .5, 0), (2, 38, .25, 1), (2.25, 38, .25, 1), (2.5, 43, .5, 0), (3, 41, .5, 0), (3.5, 39, .5, 0)]
    H = [(0, 38, 2, 0), (2, 46, 2, 0)]; H2 = [(0, 41, 2, 0), (2, 48, 1, 0), (3, 39, 1, 0)]
    plan = [A, A, B, A, H, H2, H, H2, A, B, A]
    for i, r in enumerate(plan):
        gde = r in (H, H2)
        for q, n, d, m in r:
            [g.toca((n, n + 7) if m else QUINTA(n), c(i, q), d * c.b * (1 if gde else .97), bool(m), 1. if m else .95) for g in (g1, g2)]; baj.nota("pua", n - 12, c(i, q), d * c.b * .95, 114)
        ks = [q / 4 for q in range(16) if q not in (4, 12)] if not gde else [0, .25, .5, 1.5, 1.75, 2, 2.25, 2.5, 3.5, 3.75]
        [bat.nota("bat", BOMBO, c(i, q), .1, 112, .002) for q in ks]; [bat.nota("bat", CAJA, c(i, q), .2, 120, .003) for q in (1, 3)]; [bat.nota("bat", RIDE if gde else HHO, c(i, q), .3, 88) for q in range(4)]
        if i % 2 == 0 or gde: bat.nota("bat", CRASH if i % 4 else CRASH2, c(i), 2, 112)
        [ant.pon(huehuetl(74 if q in (0, 2) else 98, k=int(q in (0, 2))), c(i, q), -10) for q in (0, .75, 1.5, 2, 2.75, 3.5)]
    [bat.nota("bat", TOM[k // 4 + 1], c(3, 2) + k * c.b / 4, .1, 104 + k, .002) for k in range(8)]; [bat.nota("bat", TOM[min(4, k // 3)], c(10, 1) + k * c.b / 4, .1, 100 + 2 * k, .002) for k in range(12)]
    # tema: flauta sobre el riff y guitarra doblada a la octava en la parte abierta
    e = Audio(); frase([(74, 1.5), (77, .5), (72, 1), (69, 1), (74, 3), (0, 1), (72, 1), (74, .5), (77, .5), (79, 2), (77, 1), (74, 1), (72, 2)], c(0, 0), c.b, lambda n, t, d, p: e.pon(soplo(n, d * .95, "flauta", p, int(t * 90)), t, -3)); ant.x += eco(e.x, c.b * .75, .3, 3)
    frase([(74, 1.5), (77, .5), (72, 1), (70, 1), (69, 2), (67, 1), (65, 1), (74, 1.5), (72, .5), (77, 1), (79, 1), (81, 3), (79, .5), (77, .5)], c(4), c.b, lambda n, t, d, p: lead.toca((n,), t, d, v=1.)); frase(LARGO, c(4), c.b, lambda n, t, d, p: (orq.nota("coro", n, t, d, 84), orq.nota("metales", n, t, d, 70)), hasta=c(8)); [acorde("cuerdas", ch, c(4 + i), c.L, 78) for i, ch in enumerate(((50, 57, 62, 65), (53, 60, 65, 69), (50, 57, 62, 65), (53, 60, 65, 72)))]
    # cierre a medio tiempo sobre «Los antiguos nunca mueren»
    d = Comp(im, z, 2)
    for i in range(2):
        for q, n, du in ((0, 38, 1.4), (1.5, 38, .45), (2, 41 if i == 0 else 46, 1.), (3, 39 if i == 0 else 48, .95)): [g.toca(QUINTA(n), d(i, q), du * d.b) for g in (g1, g2)]; baj.nota("pua", n - 12, d(i, q), du * d.b, 120)
        [bat.nota("bat", BOMBO, d(i, q), .1, 118, .002) for q in (0, .25, .5, 1.5, 1.75, 2, 2.25, 2.5, 3, 3.25, 3.5, 3.75)]; [bat.nota("bat", CAJA, d(i, q), .3, 124) for q in (1, 3)]; [bat.nota("bat", CRASH if q == 0 else HHO, d(i, q), 1, 112) for q in range(4)]; [ant.pon(huehuetl(55, 1.6), d(i, q), -5) for q in (0, 2)]
    frase([(74, 1.5), (77, .5), (72, 1), (69, 1), (74, 4)], im, d.b, lambda n, t, du, p: (orq.nota("coro", n - 12, t, du, 104), orq.nota("coro", n, t, du, 96), orq.nota("metales", n - 12, t, du, 96), lead.toca((n,), t, du))); ant.pon(soplo(50, 3.2, "caracol", None, 9), im, -1)


def s8():
    a, z = ini["s8"], fin["s8"]; c = Comp(a, z, 8); [g.toca(QUINTA(38), a, 3.2, v=.8) for g in (g1, g2)]; baj.nota("bajo", 26, a, 3, 104); bat.nota("bat", CRASH2, a, 4, 104); ant.pon(huehuetl(55, 1.6), a, 1)
    P = [(38, 50, 57, 64), (38, 50, 57, 65), (46, 53, 60, 65), (48, 55, 62, 64)]
    for i in range(4): sin.pon(almohada(P[i], c.L * 2 + 2.2, 1.4, 2., 3.6, 80 + i), c(i * 2) - .2, -6)
    ch, pa, mo = (dice("s8", w) for w in ("Chichén", "Palenque", "Monte")); tmp = Audio()
    for i in range(1, 8):
        for q, n in ((0, 74), (1.5, 69), (2.5, 77 if i % 2 else 72)): orq.nota("vibra", n, c(i, q), 2.5, 50); tmp.pon(sierra(n + 12, .16, 1.8, .2), c(i, q), -19)
        ant.pon(huehuetl(55, 1.6), c(i), -9)
    sin.x += eco(tmp.x, c.b * .75, .6, 6, 2600); e = Audio(); frase([(69, 3), (74, 3), (72, 2), (69, 4), (0, 2), (67, 2), (65, 2), (69, 6), (67, 2), (62, 6)], c(1), c.b, lambda n, t, d, p: e.pon(soplo(n, d * .95, "ocarina", p, int(t * 90)), t, -10)); ant.x += eco(e.x, .62, .55, 5, 2200); [orq.nota("campana", n, t - .05, 3, 48) for n, t in ((74, ch), (69, pa), (77, mo))]


def s9():
    a, ta, z, T = ini["s9"], dice("s9", "también", 2), fin["s9"], TL["duracion"]; c = Comp(a, z, 8); P = [(46, 53, 62, 65), (48, 55, 64, 67), (50, 57, 65, 69), (50, 57, 65, 69), (46, 53, 62, 65), (48, 55, 64, 67), (53, 57, 65, 72), (48, 55, 64, 67)]
    for i, ch in enumerate(P):
        k = i / 7; acorde("cuerdas", ch, c(i), c.L, 62 + 34 * k, (76, 100 + 22 * k)); orq.nota("contra", ch[0] - 12, c(i), c.L, 66 + 20 * k); sin.pon(almohada(ch, c.L + 1.2, .5, 1., 5, 90 + i), c(i) - .1, -11)
        for q, s in enumerate((0, 7, 12, 16, 12, 7, 12, 7)): n = ch[0] + 12 + s; n += {1: 1, 6: -1, 8: 1, 3: 1, 11: 1}.get(n % 12, 0); limp.toca((n,), c(i, q / 2), c.b * 1.6, v=.7); i > 1 and sin.pon(sierra(n + 12, c.b * .2, 6, .15), c(i, q / 2 + .25), -17, .5 - (q % 2))
        [ant.pon(lengueta(n, k=1), c(i, q), -14, -.4) for q, n in ((0, 62), (.75, 57), (1.5, 62), (2.5, 57), (3, 62), (3.5, 57))]; [ant.pon(huehuetl(74 if x == 0 else 98, k=x), c(i, q), -8) for q, x in ((0, 0), (1.5, 1), (2, 0), (3.5, 1))]
        if i > 1: baj.nota("bajo", ch[0] - 12, c(i), c.b * 2.4, 88); baj.nota("bajo", ch[0], c(i, 2.5), c.b * 1.4, 84); [bat.nota("bat", BOMBO, c(i, q), .2, 84 + 24 * k) for q in (0, 2.5)]; [bat.nota("bat", CAJA, c(i, q), .2, 72 + 40 * k) for q in (1, 3)]; [bat.nota("bat", RIDE, c(i, q / 2), .3, 48 + 24 * k) for q in range(8)]
    frase(MOTIVO + RESP, c(0), c.b, oc(-9, .15), hasta=c(4)); frase(LARGO, c(2), c.b, lambda n, t, d, p: orq.nota("corno", n, t, d, 82), hasta=ta); [bat.nota("bat", TOM[k // 2], ta - .9 + k * .11, .2, 78 + 5 * k) for k in range(8)]; bat.nota("bat", CRASH, ta, 3, 106)
    # todos juntos
    b = (z - ta) / 8; F = [(74, 1.5), (77, .5), (72, 1), (69, 1), (74, 1), (76, 1), (77, 1), (79, 1)]; frase(F, ta, b, lambda n, t, d, p: (orq.nota("violin", n + 12, t, d, 108), orq.nota("trompeta", n, t, d, 94), orq.nota("coro", n, t, d, 98), lead.toca((n,), t, d, v=.95), ant.pon(soplo(n + 12, d * .95, "flauta", p, int(t * 90)), t, -11, .3)))
    [g.toca(QUINTA(n), ta + q * b, 1.95 * b, v=.9) for g in (g1, g2) for n, q in ((38, 0), (46, 2), (41, 4), (48, 6))]; [baj.nota("pua", n, ta + q * b, 1.9 * b, 108) for n, q in ((26, 0), (34, 2), (29, 4), (36, 6))]; [orq.nota("timbal", 36, z - 1. + k * .062, .07, 50 + k * 4, .002) for k in range(16)]
    # cierre: re mayor abierto y el motivo solo
    ant.pon(huehuetl(55, 1.6), z, 1); bat.nota("bat", CRASH2, z, 4, 88); orq.nota("timbal", 38, z, 2, 104); [g.toca(QUINTA(38), z, 2.6, v=.7) for g in (g1, g2)]; [orq.nota("cuerdas", n, z, T - z, 84) for n in (50, 57, 62, 66, 69)]; orq.expr("cuerdas", z + .2, z + 5.6, 112, 18); orq.nota("contra", 38, z, 4.5, 84); sin.pon(almohada((38, 50, 57, 64, 66), T - z + .8, .4, 3., 3.5, 99), z - .1, -5)
    e = Audio(); frase([(69, 1.5), (74, .5), (69, 1), (66, 1), (62, 3)], z + 1.0, .62, lambda n, t, d, p: e.pon(soplo(n, d * .95, "ocarina", p, int(t * 90)), t, -8)); ant.x += eco(e.x, .5, .5, 4, 2400); [orq.nota("arpa", n, z + 2.95 + k * .09, 2.5, 66) for k, n in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]


if __name__ == "__main__":
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9): f()
    PAN = dict(violin=46, cuerdas=64, chelo=78, contra=82, corno=52, trompeta=74, metales=70, oboe=58, clarinete=68, arpa=36, kalimba=46, marimba=80, vibra=78, timbal=70, organo_r=56, campana=44)
    ps = []
    tec = Midi(); tec.ev = {k: orq.ev.pop(k) for k in ("organo_r", "kalimba", "marimba", "vibra", "campana") if k in orq.ev}
    for n, m, kit, rev in (("orquesta", orq, 0, 1), ("teclas", tec, 0, 1), ("bajo", baj, 0, 0), ("bateria", bat, 16, 0)):
        m.guarda(D / f"{n}.mid", PAN, kit); ps.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-R", str(rev), "-C", "0", "-o", "synth.reverb.room-size=0.7", "-o", "synth.reverb.level=0.3", "-o", "synth.polyphony=512", "-T", "wav", "-O", "s24", "-F", str(D / f"{n}.wav"), SF, str(D / f"{n}.mid")]))
    r = np.stack([ampli(g1.x, 16.), ampli(g2.x, 15.)], 1); w = r * .5 + r[:, ::-1] * .04
    s = ampli(lead.x, 9., 150., 2.); s = eco(np.stack([s, s], 1), .33, .28, 3, 2600); cl = ampli(limp.x, 1.1, 120., .5); cl = eco(np.stack([cl, np.roll(cl, 520)], 1), .29, .3, 3)
    gui.x = w + s * .30 + cl * .42; sf.write(D / "guitarras.wav", gui.x, SR, subtype="FLOAT"); sf.write(D / "antiguos.wav", ant.x, SR, subtype="FLOAT"); sf.write(D / "sintes.wav", sin.x, SR, subtype="FLOAT")
    assert not max(p.wait() for p in ps)
    for f in sorted(D.glob("*.wav")): x, _ = sf.read(f); print(f"{f.stem:10s} {len(x) / SR:6.1f} s  pico {np.abs(x).max():.2f}  RMS {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):.1f} dB")
