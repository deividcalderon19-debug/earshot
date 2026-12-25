"""Partitura original del documental, escrita como código y ejecutada con FluidSynth (MuseScore General, licencia MIT).
Un solo tema de ocho compases recorre la película: pentatónico y con flautas y tambores en el Acto I, sobre bajo de folía en el virreinato,
marcha y elegía en el siglo XIX, vals y corrido en el IV, orquesta ligera y piano en el XX. La música del Acto I es una evocación, no una reconstrucción de música antigua.
Cada escena ajusta su pulso para que quepa un número entero de compases. → audio-src/musica/{colchon,melodia,percusion}.wav"""
import json, subprocess, sys
from pathlib import Path
import mido, numpy as np
R = Path(__file__).resolve().parent.parent; TL = json.load(open(R / "src/data/timeline.json")); FPS = TL["fps"]
D = R / "audio-src/musica"; D.mkdir(parents=True, exist_ok=True); SF = "/usr/share/sounds/sf2/MuseScore_General_Full.sf2"
rng = np.random.default_rng(1521)
ESC = {"menor": [0, 2, 3, 5, 7, 8, 10], "dorico": [0, 2, 3, 5, 7, 9, 10], "mayor": [0, 2, 4, 5, 7, 9, 11], "penta": [0, 3, 5, 7, 10], "frigio": [0, 1, 3, 5, 7, 8, 10]}
I = dict(piano=0, epiano=4, clave=6, vibra=11, marimba=12, xilo=13, campana=14, organo=19, guitarra=24, bajo=32, violin=40, viola=41, chelo=42, contra=43, tremolo=44, pizz=45, arpa=46, timbal=47, cuerdas=48, cuerdas2=49, coro=52, voz=53, trompeta=56, sordina=59, trombon=57, corno=60, metales=61, oboe=68, corno_i=69, fagot=70, clarinete=71, piccolo=72, flauta=73, dulce=74, pan=75, shaku=77, ocarina=79, pad=89, padv=91, barrido=95, kalimba=108, madera=115, taiko=116, tom=117)
# frases en grados de la escala (1 = tónica; 8 = octava; 0 = silencio) y tiempos
TEMA = [(1, 2), (5, 2), (4, 1), (3, 1), (2, 2), (3, 1.5), (4, .5), (5, 2), (2, 4), (1, 2), (6, 2), (5, 1), (4, 1), (3, 2), (4, 1), (3, 1), (2, 1), (-1, 1), (1, 4)]
PROG = [1, 7, 3, 5, 6, 3, 5, 1]                 # armonía del tema, pariente de la folía
PENTA = [(1, 2), (4, 2), (3, 1), (2, 1), (1, 2), (2, 1.5), (3, .5), (4, 2), (5, 1), (4, 3), (6, 2), (5, 2), (4, 1), (3, 1), (2, 2), (3, 1), (2, 1), (1, 1), (0, 1), (1, 4)]
AIRE = [(5, 3), (6, 1), (5, 4), (3, 3), (4, 1), (2, 4), (3, 3), (5, 1), (4, 2), (3, 2), (2, 4), (0, 4)]
LAMENTO = [(8, 3), (7, 1), (6, 3), (5, 1), (4, 2), (3, 2), (2, 4), (3, 3), (4, 1), (5, 4), (4, 2), (2, 2), (1, 4)]
SALTO = [(1, 1), (3, 1), (5, 2), (6, 1), (5, 1), (3, 2), (4, 1), (5, 1), (6, 1), (4, 1), (5, 4), (8, 1), (7, 1), (6, 2), (5, 1), (4, 1), (3, 2), (4, 1), (2, 1), (-1, 2), (1, 4)]
VALS = [(1, 2), (5, 1), (4, 2), (3, 1), (2, 3), (3, 1), (4, 1), (5, 1), (8, 2), (7, 1), (6, 2), (5, 1), (4, 1), (3, 1), (2, 1), (1, 3)]
CORRIDO = [(5, 1), (5, 1), (6, 1), (5, 2), (3, 1), (4, 1), (4, 1), (3, 1), (2, 3), (2, 1), (2, 1), (3, 1), (4, 2), (2, 1), (3, 1), (2, 1), (-1, 1), (1, 3)]
SOMBRA = [(5, 4), (4, 4), (3, 6), (2, 2), (1, 8), (0, 4), (3, 4), (2, 4), (1, 8)]
class Pista:
    """eventos MIDI en segundos absolutos, por instrumento; al guardar se reparten en archivos de quince canales"""
    def __init__(s): s.ev = {}
    def nota(s, ins, n, t, d, v, hum=.008):
        t = max(0, t + rng.normal(0, hum)); v = int(np.clip(v + rng.normal(0, 3), 8, 122)); s.ev.setdefault(ins, []).extend([(t, 1, "note_on", dict(note=int(n), velocity=v)), (t + max(d, .04), 0, "note_off", dict(note=int(n)))])
    def expr(s, ins, t0, t1, a, b):
        s.ev.setdefault(ins, []).extend((t0 + (t1 - t0) * k / 12, 0, "control_change", dict(control=11, value=int(np.clip(a + (b - a) * k / 12, 1, 127)))) for k in range(13))
    def guarda(s, base, pan):
        L = sorted(x for x in s.ev if x != "bat"); G = [L[i:i + 15] for i in range(0, len(L), 15)] or [[]]; sal = []
        for g, ins in enumerate(G):
            can = {x: k + (k >= 9) for k, x in enumerate(ins)}; can |= {"bat": 9} if g == 0 and "bat" in s.ev else {}
            m = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000)); u = 0
            for x, c in can.items(): tr += [mido.Message("program_change", channel=c, program=48 if x == "bat" else I[x]), mido.Message("control_change", channel=c, control=10, value=pan.get(x, 64)), mido.Message("control_change", channel=c, control=7, value=100)]
            for t, _, tipo, kw, c in sorted(((*e, can[x]) for x in can for e in s.ev[x]), key=lambda e: (e[0], e[1])): k = int(round(t * 1000)); tr.append(mido.Message(tipo, channel=c, time=max(0, k - u), **kw)); u = max(u, k)
            f = f"{base}_{g}.mid"; m.save(f); sal.append(f)
        return sal
col, mel, per = Pista(), Pista(), Pista()
class Pieza:
    def __init__(s, t0, t1, bpm, tiempos=4, tonica=50, modo="menor", prog=PROG, comp=None):
        s.t0, s.t1 = t0, t1; s.n = comp or max(1, round((t1 - t0) * bpm / 60 / tiempos)); s.L = (t1 - t0) / s.n; s.b = s.L / tiempos; s.k = tiempos; s.r = tonica; s.e = ESC[modo]; s.modo = modo; s.prog = prog
    def g(s, d, V=False):
        """grado → nota MIDI relativa a la tónica; con V, sensible elevada en menor"""
        q = d - 1 if d > 0 else d; o, i = divmod(q, len(s.e)); x = s.e[i] + (1 if V and s.modo in ("menor", "dorico") and i == 6 else 0); return s.r + 12 * o + x
    def ac(s, i): return s.prog[i % len(s.prog)]
    def tri(s, d): return [s.g(d + k, V=d == 5) for k in ((0, 2, 4) if len(s.e) == 7 else (0, 1, 3))]
    def colchon(s, ins, v, oct=0, a=0, z=None, voces=3, sube=(70, 100)):
        z = s.n if z is None else z; ant = None; i = a
        while i < z:
            d = s.ac(i); k = 1
            while i + k < z and s.ac(i + k) == d: k += 1
            T = s.tri(d); C = [sorted([T[j] + 12 * (oct + (j < q)) for j in range(3)]) for q in range(3)]; C += [[x - 12 for x in c] for c in C]
            c = min(C, key=lambda c: abs(np.mean(c) - (np.mean(ant) if ant else s.r + 12 * oct + 7))); ant = c
            for x in (c[:voces] if voces < 3 else c): col.nota(ins, x, s.t0 + i * s.L - .06, k * s.L + .12, v)
            col.expr(ins, s.t0 + i * s.L, s.t0 + (i + k * .55) * s.L, sube[0], sube[1]); col.expr(ins, s.t0 + (i + k * .56) * s.L, s.t0 + (i + k) * s.L, sube[1], sube[0]); i += k
    def bajo(s, ins, v, pat=((0, None),), a=0, z=None, oct=-1):
        for i in range(a, s.n if z is None else z):
            d = s.ac(i); n = s.g(d) + 12 * oct; n -= 12 * (n > s.r + 12 * oct + 7)
            for p in pat:
                q, du = p[0], p[1]; col.nota(ins, n + (p[2] if len(p) > 2 else 0), s.t0 + i * s.L + q * s.b, (s.k - q if du is None else du) * s.b * .96, v + (6 if q == 0 else 0))
    def arpegio(s, ins, v, pat=(0, 1, 2, 3, 2, 1, 2, 1), oct=1, a=0, z=None, leg=1.6, donde=None):
        P = donde or col
        for i in range(a, s.n if z is None else z):
            T = s.tri(s.ac(i)); T = T + [x + 12 for x in T]; m = len(pat); dt = s.L / m
            for j, q in enumerate(pat):
                if q is not None: P.nota(ins, T[q] + 12 * oct, s.t0 + i * s.L + j * dt, dt * leg, v + (8 if j == 0 else 0) - (4 if j % 2 else 0))
    def rasgueo(s, ins, v, pat, oct=1, a=0, z=None):
        """pat: tiempos en que suena el acorde; bajo en 0"""
        for i in range(a, s.n if z is None else z):
            T = [x + 12 * oct for x in s.tri(s.ac(i))]; col.nota(ins, T[0] - 12, s.t0 + i * s.L, s.b * .9, v + 6)
            for q in pat: [col.nota(ins, x, s.t0 + i * s.L + q * s.b + .012 * j, s.b * .55, v - 6) for j, x in enumerate(T)]
    def canta(s, ins, frase, v, oct=1, a=0, z=None, sube=(74, 112), V=True):
        """toca la frase desde el compás a; se detiene al llegar a z"""
        t = s.t0 + a * s.L; fin = s.t0 + (s.n if z is None else z) * s.L - .02
        for d, k in frase:
            if t >= fin: break
            du = min(k * s.b, fin - t)
            if d: 
                i = int((t - s.t0) / s.L + 1e-3); mel.nota(ins, s.g(d, V and s.ac(i) == 5) + 12 * oct, t, du * 1.02, v, .012)
                if k * s.b > .9: mel.expr(ins, t, t + du * .5, sube[0], sube[1]); mel.expr(ins, t + du * .55, t + du, sube[1], sube[0])
            t += k * s.b
    def ritmo(s, ins, n, v, pat, a=0, z=None, d=.5):
        """pat: tiempos (o (tiempo, acento)); n: nota del instrumento"""
        for i in range(a, s.n if z is None else z):
            for q in pat: q, ac = q if isinstance(q, tuple) else (q, 0); per.nota(ins, n, s.t0 + i * s.L + q * s.b, d, v + ac)
    def crece(s, ins, n, t, dur, v0, v1, paso=.09):
        for k in range(int(dur / paso)): per.nota(ins, n, t + k * paso, paso, v0 + (v1 - v0) * k * paso / dur, .004)
S = {x["id"]: (x["f0"] / FPS, x["f1"] / FPS) for x in TL["scenes"]}
BOMBO, CAJA, TAMB, PLATO, SHK = 36, 38, 41, 49, 70
def golpe(t, v=100, plato=False):
    per.nota("taiko", 45, t, 2, v); per.nota("taiko", 38, t, 2.5, v - 8); per.nota("bat", 35, t, 1, v - 10)
    if plato: per.nota("bat", 57, t, 3, v - 30)
def compone():
    # entrada
    a, b = S["intro"]; q = a + 118 / 30; col.nota("contra", 38, a, 4.2, 66); col.nota("cuerdas", 50, a + .4, 3.6, 58); col.nota("cuerdas", 57, a + 1.6, 2.4, 56); mel.nota("shaku", 74, a + .5, 1.5, 78); mel.nota("shaku", 81, a + 2, 1.6, 84)
    [golpe(a + i * 25 / 30, 62 + 7 * i) for i in range(5)]; [per.nota("timbal", 38, a + 2.6 + k * .08, .1, 30 + 4 * k, .004) for k in range(16)]; golpe(q, 118, True)
    p = Pieza(q, b + .2, 80, prog=[1, 7], comp=1); [col.nota("cuerdas", n, q, 4, 92) for n in (38, 50, 57, 62, 65)]; [col.nota("corno", n, q, 3.6, 84) for n in (50, 57)]; [mel.nota(i, n, q + t, d, 92) for i, o in (("corno", 0), ("violin", 12)) for n, t, d in ((62 + o, .05, 1.3), (69 + o, 1.35, 1.3), (67 + o, 2.6, .5), (65 + o, 3.0, .9))]
    # portadillas: golpe, pedal y las dos primeras notas del tema con el timbre de cada acto
    for c, ins, r in (("c1", "ocarina", 50), ("c2", "coro", 50), ("c3", "corno", 48), ("c4", "clarinete", 50), ("c5", "piano", 53)):
        a, b = S[c]; golpe(a + .25, 100, c != "c1"); [col.nota("cuerdas", r + x, a + .2, 3.6, 70) for x in (-12, 0, 7)]; col.expr("cuerdas", a, a + 1.6, 60, 110); col.expr("cuerdas", a + 1.7, a + 3.9, 110, 30); [mel.nota(ins, r + 12 + x, a + t, d, 84) for x, t, d in ((0, .5, 1.1), (7, 1.6, 1.8))]; col.nota("contra", r - 12, a + .2, 3.4, 78)
    # ---- Acto I: pedal, flautas, tambores
    H = [(0, 14), 1.5, 2, (3, 6)]; H2 = [(0, 14), .75, 1.5, (2, 8), 2.75, 3.5]
    p = Pieza(*S["e01"], 66, modo="penta", prog=[1, 1, 1, 1, 4, 4, 1, 1]); p.colchon("cuerdas", 52, voces=2); p.bajo("contra", 56); p.canta("shaku", PENTA, 76, 2, 1); p.arpegio("kalimba", 50, (0, None, 2, 1, None, 3, 2, None), 1, 3); p.ritmo("taiko", 40, 52, [(0, 10), 2.5], 2); p.ritmo("madera", 60, 40, [1, 1.5, 3], 4)
    p = Pieza(*S["e02"], 74, modo="penta", prog=[1, 1, 3, 3, 1, 1, 4, 1]); p.colchon("cuerdas", 54, voces=2); p.colchon("voz", 40, 1, 4, voces=2); p.bajo("contra", 60); p.arpegio("marimba", 58, (0, 1, 2, 1, 3, 2, 1, 2), 1); p.canta("ocarina", PENTA, 74, 2, 2); p.ritmo("taiko", 40, 70, H); p.ritmo("tom", 47, 56, [.5, 1, 2.5, 3.5], 2); p.ritmo("bat", SHK, 40, [0, .5, 1, 1.5, 2, 2.5, 3, 3.5], 4)
    p = Pieza(*S["e03"], 82); p.colchon("cuerdas", 64); p.colchon("coro", 44, 0, 3); p.bajo("contra", 66); p.canta("corno", TEMA, 82, 0, 1); p.canta("pan", AIRE, 70, 2, 5); p.ritmo("taiko", 38, 78, H2); p.ritmo("tom", 50, 52, [1, 2.5, 3, 3.5]); p.arpegio("marimba", 46, (0, 2, 1, 2, 3, 2, 1, 2), 1, 2)
    p = Pieza(*S["e04"], 88, modo="penta", prog=[1, 1, 3, 1]); p.colchon("cuerdas", 44, voces=2); p.bajo("pizz", 60, ((0, 1), (2, 1), (3, 1, 7)), oct=0); p.arpegio("kalimba", 62, (0, 2, 1, 3, 2, 4, 3, 1), 1); p.canta("ocarina", PENTA, 76, 2, 1); p.canta("dulce", [(4, 1), (5, 1), (6, 2), (5, 1), (4, 1), (3, 2)] * 3, 66, 2, 6); p.ritmo("madera", 64, 50, [0, .75, 1.5, 2, 3]); p.ritmo("tom", 45, 54, [(0, 8), 1.5, 2.5]); p.ritmo("bat", SHK, 44, [.5, 1.5, 2.5, 3.5])
    p = Pieza(*S["e05"], 72, modo="frigio", prog=[1, 1, 2, 1, 6, 6, 2, 1]); p.colchon("tremolo", 50); p.colchon("cuerdas", 50, -1, voces=2); p.bajo("contra", 62); p.canta("shaku", [(1, 3), (2, 1), (1, 4), (5, 3), (4, 1), (3, 4), (4, 2), (3, 2), (2, 4), (1, 6)], 78, 2, 1); p.canta("chelo", TEMA, 70, 0, 4); p.ritmo("taiko", 36, 74, [(0, 12), 2.75, 3.25]); p.ritmo("tom", 43, 46, [1.5, 3.5], 3)
    p = Pieza(*S["e06"], 90, modo="dorico", prog=[1, 7, 4, 1, 3, 7, 4, 1]); p.colchon("cuerdas", 62); p.bajo("contra", 68, ((0, 1.5), (2, 1.5))); p.arpegio("marimba", 58, (0, 2, 3, 2, 1, 2, 3, 2), 1); p.canta("corno", SALTO, 78, 0, 1); p.canta("ocarina", SALTO, 64, 2, 1); p.ritmo("taiko", 40, 80, H2); p.ritmo("tom", 48, 60, [.5, 1, 2.5, 3, 3.5]); p.ritmo("bat", SHK, 48, [0, .5, 1, 1.5, 2, 2.5, 3, 3.5])
    p = Pieza(*S["e07"], 84); p.colchon("cuerdas", 74, sube=(80, 116)); p.colchon("coro", 58, 0, 1); p.bajo("contra", 74); p.bajo("trombon", 60, a=2, oct=0); p.canta("corno", TEMA, 90, 0, 1); p.canta("violin", TEMA, 78, 2, 1); p.canta("shaku", AIRE, 72, 2, 9); p.ritmo("taiko", 38, 88, H2, 0, p.n - 1); p.ritmo("tom", 45, 62, [1, 1.5, 3, 3.5], 0, p.n - 1); golpe(S["e07"][1] - .6, 70)
    # ---- Acto II: mar, coro, órgano, clave
    p = Pieza(*S["e08"], 62, 3, prog=[1, 7, 3, 7, 6, 3, 5, 1]); p.colchon("cuerdas", 58); p.bajo("contra", 62); p.arpegio("arpa", 60, (0, 1, 2, 3, 4, 5, 4, 3, 2, 3, 2, 1), 0); p.canta("oboe", VALS, 80, 1, 1); p.canta("violin", [(a, b) for a, b in VALS], 70, 2, 6); p.ritmo("taiko", 38, 56, [0], 2); p.ritmo("bat", 41, 40, [2.5], 4)
    a, b = S["e09"]; m = a + (b - a) * .58; p = Pieza(a, m, 100, prog=[1, 1, 6, 6, 4, 4, 5, 5]); p.arpegio("cuerdas2", 66, (0, 0, 2, 0, 1, 0, 2, 1), 0, leg=.6); p.colchon("trombon", 48, -1, 2, voces=2); p.bajo("contra", 74, ((0, 1), (1.5, 1), (3, 1))); p.canta("corno", LAMENTO, 78, 0, 1); p.ritmo("timbal", 38, 74, [(0, 12), 1.5, 2.5, 3.5]); p.ritmo("bat", CAJA, 40, [.5, 1, 1.5, 2.5, 3, 3.25, 3.5], 2)
    p = Pieza(m, b, 62, prog=[1, 6, 4, 5, 1, 1]); golpe(m, 104, True); p.colchon("coro", 66); p.colchon("cuerdas", 58, -1); p.bajo("contra", 70); p.canta("violin", LAMENTO, 78, 1, 0); p.ritmo("campana", 50, 52, [0], 0, None, 3)
    p = Pieza(*S["e10"], 68, modo="dorico", prog=[1, 7, 1, 4, 3, 7, 1, 1]); p.colchon("organo", 46); p.bajo("organo", 46, oct=0); p.colchon("coro", 62, 0, 2); p.canta("coro", TEMA, 74, 1, 0, V=False); p.canta("dulce", AIRE, 70, 2, 5, V=False); p.ritmo("campana", 62, 46, [0], 0, None, 3); p.arpegio("arpa", 40, (0, 2, 3, 2), 1, 4)
    p = Pieza(*S["e11"], 104, modo="dorico", prog=[1, 1, 7, 7, 3, 4, 1, 1]); p.rasgueo("guitarra", 66, (1, 1.5, 2.5, 3)); p.arpegio("clave", 48, (0, 2, 1, 2, 3, 2, 1, 2), 1, 2); p.bajo("contra", 66, ((0, 1.5), (2, 1.5, 7))); p.colchon("cuerdas", 48, 0, 3); p.canta("viola", SALTO, 80, 1, 2); p.canta("trompeta", SALTO, 58, 1, 7); p.ritmo("tom", 45, 66, [(0, 8), 1.5, 2.5, 3]); p.ritmo("bat", 56, 26, [1, 3], 2); p.ritmo("bat", SHK, 40, [0, .5, 1, 1.5, 2, 2.5, 3, 3.5], 1)
    p = Pieza(*S["e12"], 72); p.arpegio("guitarra", 58, (0, 2, 3, 2, 4, 3, 2, 1), 0); p.colchon("cuerdas", 50, 0, 2); p.bajo("contra", 58); p.canta("chelo", LAMENTO, 82, 0, 1); p.canta("dulce", LAMENTO, 66, 1, 5); p.ritmo("taiko", 36, 56, [0], 3)
    FOL = [1, 5, 1, 7, 3, 7, 1, 5, 1, 5, 1, 7, 3, 7, 5, 1]; p = Pieza(*S["e13"], 100, 3, prog=FOL, comp=16); p.arpegio("clave", 66, (0, 2, 3, 2, 1, 2), 1, leg=.9); p.bajo("chelo", 74, ((0, 1.9), (2, .9, 7)), oct=0); p.colchon("cuerdas", 54, 0, 2); p.canta("violin", [(1, 1), (1, 1.5), (2, .5), (-1, 2), (0, 1), (1, 1), (1, 1.5), (2, .5), (2, 2), (0, 1), (3, 1), (3, 1.5), (4, .5), (2, 2), (0, 1), (1, 1), (2, 1), (1, 1), (-1, 3), (5, 1), (4, 1), (3, 1), (2, 2), (-1, 1), (3, 1), (2, 1), (1, 1), (2, 3), (5, 1.5), (4, .5), (3, 1), (4, 1), (3, 1), (2, 1), (1, 1), (2, 1), (-1, 1), (1, 3)], 84, 1); p.canta("oboe", [(3, 3), (2, 3), (3, 3), (4, 3), (5, 3), (4, 3), (3, 3), (2, 3)], 60, 1, 8); p.colchon("coro", 40, 1, 8); p.ritmo("bat", 54, 34, [1, 2], 4)
    p = Pieza(*S["e14"], 100, tonica=53, modo="mayor", prog=[1, 5, 6, 3, 4, 1, 5, 1]); p.arpegio("clave", 58, (0, 2, 1, 2, 3, 2, 1, 2), 0, leg=.8); p.bajo("pizz", 70, ((0, 1), (2, 1, 7), (3, 1)), oct=0); p.colchon("cuerdas", 52, 0, 1); p.canta("flauta", SALTO, 78, 1, 0); p.canta("violin", SALTO, 72, 1, 6); p.ritmo("bat", CAJA, 30, [0, 1, 1.5, 2, 3], 6); p.ritmo("timbal", 41, 48, [0], 4)
    # ---- Acto III: marcha y elegía
    p = Pieza(*S["e15"], 80); p.arpegio("piano", 60, (0, 2, 3, 2, 4, 2, 3, 2), 0); p.colchon("cuerdas", 52, 0, 2); p.bajo("contra", 60); p.canta("clarinete", TEMA, 80, 1, 1); p.ritmo("bat", CAJA, 34, [0, .5, 1, 2, 2.5, 3], 7); p.ritmo("timbal", 38, 50, [0], 6)
    a, b = S["e16"]; [per.nota("campana", n, a + t, 3, 88) for n, t in ((62, .1), (57, .9), (62, 1.7), (57, 2.5))]; p = Pieza(a, b, 108); p.colchon("cuerdas", 60, 0, 1); p.arpegio("cuerdas2", 58, (0, 0, 2, 0, 1, 0, 2, 0), 0, 2, leg=.55); p.bajo("contra", 74, ((0, 1), (2, 1)), 1); p.canta("corno", TEMA, 92, 0, 2); p.canta("trompeta", SALTO, 76, 1, 8); p.ritmo("bat", CAJA, 58, [(0, 14), .75, 1, 2, 2.75, 3, 3.25, 3.5, 3.75], 1); p.ritmo("taiko", 40, 72, [0, 2], 1); p.ritmo("timbal", 38, 58, [0, 1.5, 2], 4)
    p = Pieza(*S["e17"], 98, tonica=53, modo="mayor", prog=[1, 4, 5, 1, 6, 4, 2, 5]); p.colchon("cuerdas", 66); p.bajo("contra", 70, ((0, 1), (2, 1))); p.canta("trompeta", SALTO, 80, 1, 2); p.canta("violin", SALTO, 78, 2, 6); p.colchon("metales", 46, 0, 4, p.n - 3); p.ritmo("bat", CAJA, 50, [(0, 10), 1, 1.75, 2, 3, 3.5], 1, p.n - 2); p.ritmo("timbal", 41, 62, [0, 3], 3); p.ritmo("bat", PLATO, 44, [0], 4, 5); p.colchon("tremolo", 48, 0, p.n - 3)
    p = Pieza(*S["e18"], 84, prog=[1, 4, 7, 3, 1, 4, 5, 5]); p.arpegio("pizz", 66, (0, 2, 1, 2, 3, 2, 1, 2), 0, leg=.7); p.bajo("fagot", 66, ((0, 1), (2, 1, 7)), oct=0); p.colchon("cuerdas", 50, 0, 3); p.canta("oboe", AIRE, 76, 1, 1); p.canta("clarinete", TEMA, 74, 1, 5); p.arpegio("piano", 46, (0, None, 2, None, 3, None, 2, None), 1, 4); p.ritmo("bat", CAJA, 34, [0, .5, 1, 2, 3], 6)
    p = Pieza(*S["e19"], 86, prog=[1, 1, 6, 4, 1, 6, 5, 5]); p.colchon("tremolo", 54, 0, 0, 5); p.colchon("cuerdas", 60, -1); p.bajo("contra", 76, ((0, 1.5), (2, 1.5))); p.canta("trombon", LAMENTO, 74, 0, 1, 6); p.canta("chelo", LAMENTO, 86, 1, 6); p.colchon("coro", 48, 0, 6); p.ritmo("bat", CAJA, 54, [(0, 10), .5, .75, 1, 2, 2.5, 2.75, 3], 1, 7); p.ritmo("timbal", 38, 72, [0, 1.5, 3], 1, 7); p.ritmo("taiko", 36, 74, [0], 0)
    p = Pieza(*S["e20"], 94, tonica=48); p.arpegio("piano", 60, (0, 2, 3, 4, 3, 2, 3, 2), 0); p.colchon("cuerdas", 60); p.bajo("contra", 68, ((0, 1.5), (2, 1.5))); p.canta("corno", TEMA, 84, 1, 1); p.canta("violin", AIRE, 78, 2, 5); p.ritmo("timbal", 36, 58, [(0, 8), 2.5], 3); p.ritmo("bat", CAJA, 36, [0, 1, 1.5, 2, 3, 3.5], 5)
    p = Pieza(*S["e21"], 108, 3, prog=[1, 1, 4, 4, 5, 5, 1, 1, 6, 6, 3, 3, 5, 5, 1, 1]); p.rasgueo("pizz", 60, (1, 2), 0); p.colchon("cuerdas", 50, 0, 2); p.canta("violin", [(5, 3), (8, 2), (7, 1), (6, 3), (4, 3), (4, 2), (3, 1), (2, 3), (3, 3), (5, 3), (6, 2), (8, 1), (7, 3), (5, 2), (4, 1), (3, 3), (2, 3), (-1, 3), (1, 6)], 82, 1, 1); p.canta("clarinete", VALS, 72, 1, 12); p.arpegio("arpa", 44, (0, 2, 3, 4, 3, 2), 0, 4); p.bajo("contra", 58); p.ritmo("timbal", 38, 48, [0], 10)
    p = Pieza(*S["e22"], 112, modo="dorico", prog=[1, 1, 7, 7, 4, 4, 1, 1]); p.arpegio("cuerdas2", 56, (0, 2, 1, 2) * 4, 0, leg=.5); p.bajo("contra", 70, ((0, 1), (1, 1, 7), (2, 1), (3, 1, 7))); p.canta("oboe", SALTO, 80, 1, 1); p.canta("corno", TEMA, 76, 0, 7); p.ritmo("bat", SHK, 46, [0, .25, .5, 1, 1.25, 1.5, 2, 2.25, 2.5, 3, 3.25, 3.5]); p.ritmo("bat", CAJA, 34, [0, .5, 1, 1.5, 2, 2.5, 3, 3.5], 3); p.colchon("cuerdas", 46, 0, 4)
    # ---- Acto IV: salón, elegía, corrido
    p = Pieza(*S["e23"], 150, 3, tonica=53, modo="mayor", prog=[1, 1, 5, 5, 5, 5, 1, 1, 6, 6, 2, 2, 5, 5, 1, 1]); p.rasgueo("piano", 62, (1, 2), 0); p.colchon("cuerdas", 48, 0, 4); p.canta("flauta", [(5, 2), (3, 1), (5, 2), (3, 1), (2, 3), (4, 3), (4, 2), (2, 1), (4, 2), (2, 1), (1, 3), (3, 3), (6, 2), (5, 1), (3, 2), (1, 1), (4, 3), (2, 3), (5, 2), (4, 1), (2, 1), (3, 1), (2, 1), (1, 6)], 78, 1, 2); p.canta("violin", [(5, 6), (6, 6), (5, 6), (3, 6)], 60, 1, 10); p.ritmo("bat", 80, 34, [0], 8)
    p = Pieza(*S["e24"], 72, prog=[1, 1, 6, 6, 4, 4, 5, 5]); p.arpegio("piano", 58, (0, None, 0, 2, None, 0, 1, None), -1, leg=1.2); p.colchon("cuerdas", 52, -1); p.bajo("contra", 68); p.canta("chelo", LAMENTO, 86, 1, 1); p.canta("clarinete", LAMENTO, 70, 1, 5); p.ritmo("taiko", 36, 66, [(0, 8), 2.5], 2); p.ritmo("bat", CAJA, 34, [3, 3.25, 3.5, 3.75], 4)
    p = Pieza(*S["e25"], 138, 3, tonica=55, modo="mayor", prog=[1, 1, 1, 5, 5, 5, 5, 1, 4, 4, 1, 1, 5, 5, 1, 1]); p.rasgueo("guitarra", 78, (1, 2), 0); p.canta("violin", CORRIDO * 3, 80, 1, 2); p.canta("trompeta", CORRIDO, 66, 1, 10, 18); p.bajo("contra", 66, ((0, 1), )); p.colchon("cuerdas", 44, 0, 8); p.ritmo("taiko", 40, 58, [0], 6); p.ritmo("bat", CAJA, 40, [0, 1, 1.5, 2, 2.5], 10)
    p = Pieza(*S["e26"], 104, prog=[1, 1, 6, 6, 3, 7, 5, 5]); p.arpegio("cuerdas2", 62, (0, 0, 2, 0, 1, 0, 2, 1), 0, leg=.6); p.colchon("cuerdas", 56, 0, 2); p.bajo("contra", 76, ((0, 1), (1.5, 1), (3, 1))); p.canta("trompeta", LAMENTO, 72, 1, 1); p.canta("corno", TEMA, 86, 0, 5); p.canta("violin", AIRE, 78, 2, 8); p.ritmo("bat", CAJA, 52, [(0, 12), .5, 1, 1.5, 2, 2.75, 3, 3.5], 1, p.n - 3); p.ritmo("taiko", 38, 74, [0, 2.5], 1); p.ritmo("timbal", 38, 58, [0, 3], p.n - 4)
    # ---- Acto V: orquesta, danzón y cuerdas, piano solo, pulso electrónico
    p = Pieza(*S["e27"], 86, tonica=53, modo="mayor", prog=[1, 6, 4, 5, 1, 3, 4, 5]); p.arpegio("piano", 60, (0, 2, 3, 2, 4, 2, 3, 2), 0); p.colchon("cuerdas", 54, 0, 1); p.bajo("contra", 60); p.canta("clarinete", SALTO, 78, 1, 1); p.canta("sordina", AIRE, 64, 1, 6); p.ritmo("bat", CAJA, 28, [0, 1, 2, 3], 5)
    p = Pieza(*S["e28"], 128, 3, tonica=50, modo="mayor", prog=[1, 1, 4, 5, 1, 1, 5, 5, 6, 6, 4, 4, 5, 5, 1, 1]); p.arpegio("marimba", 62, (0, 2, 3, 1, 2, 3), 1, leg=1); p.bajo("pizz", 72, ((0, 1.4), (1.5, 1.4, 7)), oct=0); p.colchon("cuerdas", 56, 0, 2); p.canta("corno", [(1, 3), (5, 3), (6, 2), (5, 1), (3, 3), (4, 2), (3, 1), (2, 2), (4, 1), (5, 6), (6, 3), (8, 3), (7, 2), (6, 1), (5, 3), (4, 2), (3, 1), (2, 3), (1, 6)], 84, 1, 1); p.canta("violin", VALS * 2, 74, 2, 9); p.ritmo("tom", 48, 60, [(0, 8), 1.5, 2], 2); p.ritmo("bat", SHK, 44, [0, .5, 1, 1.5, 2, 2.5], 2); p.ritmo("timbal", 38, 54, [0], 8)
    p = Pieza(*S["e29"], 116, tonica=53, modo="mayor", prog=[1, 6, 2, 5, 3, 6, 2, 5]); p.bajo("bajo", 82, ((0, 1), (1, 1, 4), (2, 1, 7), (3, 1, 9)), oct=-1); p.arpegio("vibra", 58, (0, None, 2, None, 3, 1, None, 2), 1); p.colchon("cuerdas", 52, 0, 2); p.canta("sordina", SALTO, 74, 1, 2); p.canta("clarinete", SALTO, 70, 1, 8); p.ritmo("bat", 42, 44, [0, 1, 1.66, 2, 3, 3.66]); p.ritmo("bat", CAJA, 28, [1, 3]); p.ritmo("bat", 63, 38, [.5, 1.5, 2, 3.5], 3); p.rasgueo("piano", 46, (.66, 2.66), 0, 4)
    a, b = S["e30"]; m = a + (b - a) * .47; p = Pieza(a, m, 58, prog=[1, 1, 6, 6]); p.canta("piano", SOMBRA, 62, 1, 0); p.colchon("cuerdas", 42, -1); p.bajo("piano", 46)
    p = Pieza(m, b, 88, prog=[1, 1, 6, 4]); p.arpegio("piano", 54, (0, 0, 2, 0, 1, 0, 2, 0), 0, leg=.8); p.colchon("cuerdas", 52, 0, 1); p.bajo("contra", 64, ((0, 1), (2, 1))); p.canta("chelo", LAMENTO, 76, 0, 1); p.ritmo("madera", 72, 30, [0, 1, 2, 3])
    p = Pieza(*S["e31"], 104, tonica=50, modo="dorico", prog=[1, 1, 3, 3, 7, 7, 4, 4]); p.colchon("pad", 60); p.arpegio("epiano", 60, (0, 2, 3, 2, 4, 2, 3, 1), 1); p.bajo("bajo", 72, ((0, .5), (.75, .5), (1.5, 1), (3, .5))); p.canta("violin", AIRE, 74, 1, 2); p.canta("piano", TEMA, 66, 1, 6, V=False); p.ritmo("bat", 36, 58, [0, 2]); p.ritmo("bat", 42, 36, [.5, 1.5, 2.5, 3.5]); p.ritmo("bat", 37, 34, [1, 3], 4)
    # ---- final: el tema completo, la flauta del Acto I al fondo y resolución en mayor
    p = Pieza(*S["e32"], 84, prog=[1, 7, 3, 5, 6, 3], comp=6); p.colchon("cuerdas", 80, sube=(84, 120)); p.colchon("coro", 60); p.bajo("contra", 78); p.canta("violin", TEMA, 88, 2); p.canta("corno", TEMA, 90, 0); p.canta("shaku", PENTA, 60, 2, 2, V=False); p.arpegio("piano", 58, (0, 2, 3, 4, 5, 4, 3, 2), 0); p.ritmo("taiko", 38, 84, H2, 1); p.ritmo("bat", CAJA, 44, [0, 1, 1.5, 2, 3, 3.5], 3); p.ritmo("timbal", 38, 60, [0, 2.5], 2)
    a, b = S["cierre"]; golpe(a + .8, 108, True)
    for t, C in ((.0, (43, 55, 59, 62)), (.8, (38, 50, 57, 62, 66)), (4.2, (38, 50, 57, 64, 66))): [col.nota("cuerdas", n, a + t, 3.6 if t else 1, 72) for n in C]
    [col.nota("arpa", n, a + 1 + .12 * k, 3, 66) for k, n in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]; [mel.nota("shaku", n, a + t, d, 74) for n, t, d in ((74, 2.4, 1.4), (81, 3.8, 1.2), (79, 5, .5), (78, 5.5, 1.8))]; col.expr("cuerdas", a + 4.4, a + 7.9, 108, 20)
    p = Pieza(S["creditos"][0], S["creditos"][1], 88, modo="menor", prog=[1, 7, 3, 5, 6, 3, 5, 1], comp=8); p.arpegio("piano", 54, (0, 2, 3, 2, 4, 2, 3, 2), 0, 0, 7); p.canta("piano", TEMA, 74, 1); p.colchon("cuerdas", 46, 0, 2); p.canta("chelo", TEMA, 62, 0, 0); p.bajo("contra", 50, a=2)
if __name__ == "__main__":
    compone(); cmds = []
    PAN = dict(piano=60, clave=78, vibra=80, marimba=42, organo=64, guitarra=46, violin=44, viola=74, chelo=80, contra=84, arpa=36, corno=50, trompeta=76, sordina=74, trombon=82, oboe=58, fagot=72, clarinete=68, flauta=60, dulce=54, pan=74, shaku=56, ocarina=70, kalimba=48, madera=86, taiko=60, tom=44, timbal=74, campana=40, epiano=52)
    for n, p in (("colchon", col), ("melodia", mel), ("percusion", per)):
        for f in p.guarda(D / n, PAN): cmds.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", "48000", "-R", "1", "-C", "0", "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.level=0.35", "-o", "synth.polyphony=512", "-T", "wav", "-O", "s24", "-F", f.replace(".mid", ".wav"), SF, f]))
        print(n, sum(map(len, p.ev.values())), "eventos", len(p.ev), "instrumentos")
    sys.exit(max(c.wait() for c in cmds))
