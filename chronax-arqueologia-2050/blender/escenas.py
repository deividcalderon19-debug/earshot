"""Reconstrucciones hipotéticas y escenas de laboratorio en Blender (Cycles).

  python blender/escenas.py teo | selva | avion | adn | obsidiana | galeria | juego     (ESC y SPP bajan la calidad para pruebas)

Medidas de Teotihuacan: Pirámide del Sol ~222 m de lado y 63 m de alto; Pirámide de la Luna ~150 × 130 m y 43 m; Calzada de
los Muertos ~45 m de ancho; Ciudadela 400 m de lado. Colores, casas, vegetación y remates son hipotéticos (docs/fuentes.md).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import *

ROJO, CAL, OCRE = "#7A3226", "#D3C4A4", "#A97A44"
PRUEBA = int(os.environ.get("CLAVES_N", 0))
def rinde(toma, ojo, mira, fov, claves, **k):
    if os.environ.get("SOLO_T") and toma not in os.environ["SOLO_T"].split(","): return
    graba(toma, ojo, mira, fov, min(claves, PRUEBA or claves), **k)


# ------------------------------------------------------------------ Teotihuacan
def conjunto(o, x, y, a, b, r):
    """conjunto departamental: muro perimetral, cuartos, pórticos y patios"""
    cal = estuco(r.choice([CAL, "#C4B28E", "#CBB893"]), gasto=.7); rj = estuco(r.choice([ROJO, ROJO, "#8C5038"]), "#4C1E16", .6); pi_ = estuco("#B8A585", "#6F6049", .8)
    o.caja(x, y, 0, a, b, .7, pi_); h0 = 3.6
    for q in (-1, 1): o.caja(x + q * (a / 2 - .5), y, .7, 1, b, h0, rj); o.caja(x, y + q * (b / 2 - .5), .7, a, 1, h0, rj)
    n, m = 4, 4; w, d = (a - 3) / n, (b - 3) / m; pat = {(1, 1), (2, 2)} if r.random() < .5 else {(1, 2), (2, 1)}; pat.add((r.randrange(n), r.randrange(m)))
    for i in range(n):
        for j in range(m):
            X, Y = x + (i - 1.5) * w, y + (j - 1.5) * d
            if (i, j) in pat:
                if r.random() < .5: o.caja(X, Y, .7, w * .3, d * .3, 1.4, rj)
                continue
            h = r.uniform(3.4, 5.1); o.caja(X, Y, .7, w * .94, d * .94, h, cal); o.caja(X, Y, .7 + h, w * .97, d * .97, .5, rj); o.caja(X, Y, .75 + h, w * .84, d * .84, .5, pi_)
            for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (i + di, j + dj) in pat: o.caja(X + di * w * .47, Y + dj * d * .47, .7, .3 if di else w * .5, .3 if dj else d * .5, h * .72, liso("#1C120D"))

def templo(o, x, y, z, a, g, h=5):
    o.caja(x, y, z, a, a * .8, h, estuco(CAL, gasto=.5), g=g); o.caja(x, y, z + h * .7, a * 1.05, a * .85, h * .3, estuco(ROJO, gasto=.5), g=g); c, s = math.cos(g), math.sin(g); py = -a * .4
    o.caja(x - s * py, y + c * py, z, a * .42, .4, h * .6, liso("#1C0F0B"), g=g)
    for k in range(-3, 4): px = k * a * .14; o.caja(x + c * px, y + s * px, z + h, a * .07, a * .07, 1.2, estuco(ROJO), g=g)

def ciudad():
    limpia(); cielo(15, 108, nubes=.55, sol=5.2, color_sol="#FFC98A", cenit="#3F6A92", horizonte="#F0C590", difuso=.62); o = Obra(); r = random.Random(4)
    norte = cerros(2500, 760, 1500, 2)
    def relieve(X, Y): return norte(X, Y) + 520 * np.exp(-((X + 500) / 1700) ** 2 - ((Y - 4700) / 1250) ** 2) * (.7 + .5 * ruido2(X / 500 + 3, Y / 500 + 9, 5)) + 3 * (ruido2(X / 160 + 7, Y / 160 + 2, 4) - .5) * np.clip(np.hypot(X, Y) / 900 - .9, 0, 1)
    rejilla(16000, 640, relieve, suelo("#5F5636", "#3F4526", "#7A6A46", .35))
    rj, cal, piso = estuco(ROJO, "#4C1D15", .65, .3), estuco(CAL, "#8A7858", .6, .5), estuco("#BBA988", "#7A6A50", .85, .12)
    o.caja(0, 60, 0, 46, 1640, .5, piso); x0 = 205; o.caja(x0, 0, 0, 330, 330, 3, piso); z = 3; cuerpos = ((222, 186, 18), (172, 140, 13), (128, 100, 11), (90, 66, 12), (54, 40, 8))
    for a1, a2, h in cuerpos: o.tronco(x0, 0, z, a1, a1, h, rj, a2, a2); o.caja(x0, 0, z + h - .9, a2 + 1, a2 + 1, 1.1, cal); z += h
    templo(o, x0, 0, z, 17, -pi / 2, 7); z = 3
    for a1, a2, h in cuerpos: o.escalera(x0 - a2 / 2, 0, z, 17 if a1 > 90 else 12, (a1 - a2) / 2 + 1, h, cal, g=-pi / 2, alfarda=rj, wa=1.6); z += h
    for k in range(3): talud_tablero(o, x0 - 122 + 6 * k, 0, 3 + 4 * k, 34 - 12 * k, 56 - 10 * k, 4, rj, cal, rj)
    y0, z = 800, 0
    for a1, a2, h in ((150, 128, 13), (118, 98, 11), (90, 74, 9), (64, 50, 8)):
        o.tronco(0, y0, z, a1, a1 * .88, h, rj, a2, a2 * .88); o.caja(0, y0, z + h - .8, a2 + 1, a2 * .88 + 1, 1, cal); o.escalera(0, y0 - a2 * .44, z, 18 if a1 > 100 else 14, (a1 - a2) * .44 + 1, h, cal, alfarda=rj, wa=1.5); z += h
    templo(o, 0, y0, z, 18, 0, 7); talud_tablero(o, 0, 640, .5, 26, 26, 3, rj, cal, rj); o.escalera(0, 627.6, .5, 8, 3, 3, cal, alfarda=rj)
    for q in range(5): w = 66 - q * 9; talud_tablero(o, 0, y0 - 78, q * 3.3, w, 34 - q * 3, 3.3, rj, cal, rj)
    o.escalera(0, y0 - 78 - 11, 0, 15, 22, 16.5, cal, alfarda=rj, wa=1.3); o.caja(0, 660, 0, 200, 190, .6, piso)
    for (x, y, g) in [(q * 88, y, -q * pi / 2) for q in (-1, 1) for y in (700, 640, 585)]:
        for q in range(3): talud_tablero(o, x, y, q * 3.4, 40 - q * 7, 40 - q * 7, 3.4, rj, cal, rj)
        c, s = math.cos(g), math.sin(g); o.escalera(x + s * 13, y - c * 13, 0, 11, 12, 10.2, cal, g=g, alfarda=rj); templo(o, x, y, 10.2, 13, g)
    for q in (-1, 1):
        y = -740
        while y < 540:
            a = r.uniform(24, 40)
            if not (q > 0 and (-175 < y < 175)):
                n = r.choice([1, 2, 2, 3]); g = -q * pi / 2
                for k in range(n): talud_tablero(o, q * (26 + a / 2), y, k * 3.3, a - k * 6, a - k * 6, 3.3, rj, cal, rj)
                o.escalera(q * (26 + 1 + (n - 1) * 3), y, 0, a * .3, 3 + n * 2.6, 3.3 * n, cal, g=g, alfarda=rj, wa=.9); templo(o, q * (26 + a / 2 + 1), y, 3.3 * n, a * .42, g, 4.6)
            y += a + r.uniform(4, 11)
    o.caja(240, -560, 0, 400, 400, 1, piso)
    for (x, y, a, b) in ((240, -365, 400, 32), (240, -755, 400, 32), (424, -560, 32, 360), (56, -560, 32, 400)): talud_tablero(o, x, y, 1, a, b, 6, rj, cal, rj)
    for k in range(6): talud_tablero(o, 330, -560, 1 + k * 3.2, 64 - k * 8, 64 - k * 8, 3.2, rj, estuco("#5D7F6C", "#3B4F42", .6), rj)
    o.cierra(); o = Obra(); casas = set()
    for i in range(-19, 21):
        for j in range(-17, 21):
            x, y = i * 68, j * 68 + 20
            if abs(x) < 95 or (30 < x < 400 and abs(y) < 195) or (20 < x < 470 and -800 < y < -325) or (abs(x) < 145 and y > 520) or r.random() < .06 + ((abs(i) - 4) ** 2 + (j - 1) ** 2) * .0022: continue
            casas.add((i, j)); conjunto(o, x + r.uniform(-3, 3), y + r.uniform(-3, 3), r.uniform(54, 61), r.uniform(54, 61), r)
    o.cierra(); zz = lambda x, y: float(relieve(np.float64(x), np.float64(y)))
    libre = lambda q: (lambda x, y: None if (round(x / 68), round((y - 20) / 68)) in casas and abs((x + 34) % 68 - 34) < 29 and abs((y - 20 + 34) % 68 - 34) < 29 or abs(x) < 75 or (30 < x < 400 and abs(y) < 180) or (20 < x < 470 and -790 < y < -330) or (abs(x) < 130 and y > 520) else (x, y))(q.uniform(-1500, 1500), q.uniform(-1400, 1600))
    bosque(3000, libre, ("fronda", "fronda", "maguey", "nopal"), esc=(1, 2.1)); bosque(2600, lambda q: (lambda x, y: (x, y) if abs(x) > 1350 or y > 1450 or y < -1250 else None)(q.uniform(-3600, 3600), q.uniform(-2400, 3800)), ("fronda", "fronda", "cipres"), z=zz, esc=(1.6, 3.6), sem=9)
    gente(520, rect(-22, 22, -520, 520), sem=2); gente(360, rect(-66, 66, 440, 716, ((0, 640, 28, 28),)), sem=5)

def teo():
    ciudad()
    # vuelo: sale de la Ciudadela, sigue la calzada y termina frente a la Pirámide del Sol
    rinde("teo_vuelo", [(-160, -1060, 250), (-190, -760, 190), (-215, -430, 150), (-235, -215, 150)], [(60, -160, 0), (95, 40, 5), (125, 90, 12), (150, 55, 22)], [44, 45, 48, 52], 13)
    # retroceso alto que deja ver la ciudad completa: cierre del video
    rinde("teo_alta", [(-330, -330, 170), (-430, -520, 250), (-560, -820, 380)], [(110, 90, 0), (90, 160, 0), (60, 260, 0)], [44, 44, 46], 9)
    # calzada: a unos metros del piso, con la Pirámide de la Luna al fondo
    rinde("teo_calzada", [(-17, 330, 9), (-14, 372, 12), (-9, 420, 16)], [(4, 760, 22), (4, 775, 22), (2, 790, 22)], [50, 49, 48], 5)
    # vuelta corta a la Pirámide del Sol
    rinde("teo_sol", [(-150, -330, 95), (-190, -190, 100), (-205, -40, 112)], [(170, 10, 14), (170, 14, 16), (170, 16, 18)], [50, 50, 50], 6)
    # misma vista que la fotografía tomada desde la Pirámide de la Luna
    rinde("teo_luna", [(-14, 742, 40)], [(150, 60, 14)], [44], 1)


# ------------------------------------------------------------------ selva y avión con sensor
def copa(sem, mat):
    """copa vista desde arriba: racimos irregulares de follaje"""
    ll = ("copa", sem)
    if ll in _protos: return _protos[ll]
    r = np.random.default_rng(sem); V, F, n0 = [], [], 0; R0 = r.uniform(5, 8)
    for k in range(r.integers(9, 15)):
        d = R0 * .62 * r.random() ** .5; a = r.uniform(0, 6.28); c = np.array([d * math.cos(a), d * math.sin(a), 13 + r.uniform(-1.4, 2.2) - .16 * d]); rr = R0 * r.uniform(.30, .5); n, m = 22, 14
        t = np.linspace(0, math.pi, m); p = np.linspace(0, 2 * math.pi, n, endpoint=False); T, Q = np.meshgrid(t, p, indexing="ij"); u = np.stack([np.sin(T) * np.cos(Q), np.sin(T) * np.sin(Q), np.cos(T)], -1)
        e = 1 + .5 * (ruido2(u[..., 0] * 3 + 40 + 9 * k, u[..., 1] * 3 + u[..., 2] * 2.3 + 40 + sem, 4) - .5) + r.normal(0, .045, T.shape); v = (u * e[..., None] * rr * np.array([1, 1, .72]) + c).reshape(-1, 3); i = np.arange(n * m).reshape(m, n); q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); V.append(v); F.append(q + n0); n0 += len(v)
    me = bpy.data.meshes.new("copa"); me.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(F).tolist()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [False] * len(me.polygons)); me.update(); _protos[ll] = me; return me
_protos = {}

def follaje(c1, c2, c3):
    m = Mat("follaje"); i = m.nodo("ShaderNodeObjectInfo"); k = m.rampa(i.outputs["Random"], [(0, c1), (.55, c2), (1, c3)]); k = m.mezcla(k, "#0C1408", m.rampa(m.ruido(1.1, 4), [(.35, (.75,) * 3 + (1,)), (.62, (0, 0, 0, 1))])); return m.color(k).pon(rug=.72, sss=.0, espec=.25).m

def dosel():
    limpia(); _protos.clear(); cielo(24, 62, nubes=.4, sol=4.6, color_sol="#FFD7A0", cenit="#4D7BA3", horizonte="#EBD3AC", difuso=.7); r = random.Random(3); f = lambda X, Y: 16 * (ruido2(X / 210 + 5, Y / 210 + 8, 4) - .5) + 60 * np.clip((np.abs(X) + .6 * np.maximum(Y - 700, 0)) / 1500 - .35, 0, 1) * ruido2(X / 500, Y / 500 + 3, 4)
    rejilla(5200, 260, f, suelo("#1A2411", "#141C0D", "#242A16", .4), cy=900); mats = [follaje("#24381A", "#38512A", "#5B6B32"), follaje("#1F3420", "#2F4A2C", "#48602F"), follaje("#3B4A20", "#5A6630", "#7C7A3C")]; ps = [copa(s, mats[0 if s < 5 else 1 if s < 9 else 2]) for s in range(11)]
    for k in range(26000):
        y = r.uniform(-260, 2300); x = r.uniform(-1, 1) * (170 + .62 * (y + 260)); esc = r.uniform(.9, 1.6) * (1 + max(0, y - 900) / 2200); pon(r.choice(ps), x, y, float(f(np.float64(x), np.float64(y))) - 3 + r.uniform(-1.5, 2), esc, r.random() * 6.3)

def selva():
    dosel(); rinde("selva", [(-26, -210, 118), (-22, 40, 122), (-16, 300, 126)], [(26, 60, 10), (26, 320, 10), (26, 590, 10)], [50, 50, 50], 10)

def avion():
    """bimotor de ala alta con el sensor bajo el fuselaje; se rinde aparte con fondo transparente"""
    limpia(); cielo(24, 62, nubes=.4, sol=4.6, color_sol="#FFD7A0", cenit="#4D7BA3", horizonte="#EBD3AC", difuso=.75); o = Obra(); bl = liso("#E9E6DD", .28, 0, .04); az = liso("#1E5A63", .3, 0, .05); os_ = liso("#15191C", .25); me = metal("#9AA0A4", .3)
    pf = [(-6.6, .10, .75), (-6.0, .30, .72), (-4.2, .52, .55), (-1.8, .82, .2), (0, .95, .05), (2.2, .95, .02), (3.6, .84, -.02), (4.7, .56, -.14), (5.25, .24, -.24), (5.4, .03, -.27)]; n = 28; V, F = [], []
    for (y, ra, dz) in pf: V += [(ra * math.cos(2 * pi * i / n), y, dz + ra * 1.08 * math.sin(2 * pi * i / n)) for i in range(n)]
    for j in range(len(pf) - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    o.malla(V, F, bl, True)
    def ala(x0, x1, y0, c0, y1, c1, z0, z1, g, mat):
        q = [(1, 0), (.72, .5), (.3, .62), (.05, .3), (0, 0), (.1, -.25), (.5, -.22)]; v = [(x, y + c * (a - .5), z + g * c * b) for x, y, c, z in ((x0, y0, c0, z0), (x1, y1, c1, z1)) for a, b in q]; m = len(q); o.malla(v, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))], mat, False)
    for s in (-1, 1):
        ala(0, s * 8.6, .9, 2.1, .7, 1.25, 1.0, 1.22, .16, bl); ala(s * 7.7, s * 8.65, .72, 1.34, .7, 1.24, 1.205, 1.225, .17, az); ala(0, s * 3.0, -5.9, 1.4, -6.1, .8, 1.0, 1.05, .11, bl)
        o.tubo((s * 2.7, -.3, .78), (s * 2.7, 2.7, .74), .34, bl, .42, 18); o.esfera(s * 2.7, 2.72, .74, .42, az, sy=.7); o.cil(s * 2.7, 3.0, .74, .05, .01, me)
    v = [(0, -5.0, .8), (0, -6.75, .85), (0, -7.0, 3.2), (0, -6.0, 3.2)]; o.malla([(x + d, y, z) for d in (-.07, .07) for x, y, z in v], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], az)
    for s in (-1, 1):
        for k in range(5): o.caja(s * .93, 1.9 - k * .78, .12, .06, .46, .42, os_)
    o.caja(0, 4.05, .28, 1.05, .8, .32, os_, .8, .3); o.caja(0, .2, -1.32, .66, 1.05, .4, os_); o.cil(0, .2, -1.42, .24, .12, luz("#8FD6FF", 9), n=24)
    d = Mat("disco"); d.pon(color=hexa("#20262A"), alfa=.16, rug=.6)
    for s in (-1, 1):
        n = 40; o.malla([(s * 2.7 + 1.18 * math.cos(2 * pi * i / n), 3.06, .74 + 1.18 * math.sin(2 * pi * i / n)) for i in range(n)], [tuple(range(n))], d.m)
    o.cierra(); bpy.context.scene.render.film_transparent = True
    rinde("avion", [(-7.4, -26.5, 14.6), (-6.2, -25.6, 13.2), (-4.4, -24.6, 12.0)], [(.9, 1.6, -4.6), (.7, 1.4, -4.2), (.5, 1.0, -3.9)], [50, 50, 50], 5, lejos=500)


# ------------------------------------------------------------------ ADN antiguo
def satin(c, rug=.34, brillo=0., capa=.5):
    m = Mat("satin"); m.pon(color=hexa(c), rug=rug, capa=capa, sss=.12); 
    if brillo: m.pon(luz=hexa(c), brillo=brillo)
    return m.m

def adn():
    """doble hélice con tramos perdidos: el ADN antiguo se conserva en fragmentos cortos"""
    limpia(); cielo(20, 40, nubes=0, sol=0, cenit="#0B1A1E", horizonte="#05090A", difuso=.35); o = Obra(); r = random.Random(8); bases = [satin("#2FA57F"), satin("#3E9BD6"), satin("#D9B36A"), satin("#B4533A")]; pares = {0: 3, 3: 0, 1: 2, 2: 1}; esq = satin("#E8DEC9", .28); esq2 = satin("#7FB8B0", .28)
    R0, paso, gi = 1.0, .332, math.radians(34.3); N = 74; falta = {k for a, b in ((9, 12), (24, 26), (39, 43), (57, 59)) for k in range(a, b)}
    p = lambda k, f, rr=R0: (rr * math.cos(k * gi + f), rr * math.sin(k * gi + f), (k - N / 2) * paso)
    def cordon(k0, k1, f, m, ra=.115, n=14):
        V, F = [], []; M = max(2, int((k1 - k0) * 8)); arriba = Vector((0, 0, 1))
        for i in range(M + 1):
            k = k0 + (k1 - k0) * i / M; P_ = Vector(p(k, f)); t = (Vector(p(k + .01, f)) - P_).normalized(); u = t.cross(arriba).normalized(); w = t.cross(u); cierre = min(1, math.sqrt(max(0, 1 - max(0, 1 - min(i, M - i) / 3) ** 2)) + .02); pulso = 1 + .22 * math.cos(2 * pi * k) ** 6
            V += [tuple(P_ + (u * math.cos(2 * pi * q / n) + w * math.sin(2 * pi * q / n)) * ra * cierre * pulso) for q in range(n)]
        for i in range(M): F += [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for q in range(n)]
        o.malla(V, F, m, True)
    tramos, ini = [], 0
    for k in range(N + 1):
        if k == N or k in falta:
            if k - ini > 1: tramos.append((ini - .3, k - .6))
            ini = k + 1
    for a, b in tramos: cordon(a, b, 0, esq); cordon(a, b, math.radians(145), esq2)
    for k in range(N):
        if k in falta: continue
        b = r.randrange(4); A, B = Vector(p(k, 0, .93)), Vector(p(k, math.radians(145), .93)); C = (A + B) / 2; e = (B - A) * .035; o.tubo(A, C - e, .075, bases[b], n=12); o.tubo(C + e, B, .075, bases[pares[b]], n=12)
    for k in range(70):
        a = r.uniform(0, 6.28); d = r.uniform(3, 10); o.esfera(d * math.cos(a), d * math.sin(a), r.uniform(-9, 9), r.uniform(.015, .05), satin("#CDB88C", .4, 1.4), n=8, m=6)
    o.cierra(); foco((-5, -6, 5), (0, 0, 0), 900, "#FFE2B8", 3); foco((6, 3, 1), (0, 0, 0), 520, "#8CD3EE", 3); foco((-3, 6, -4), (0, 0, -1), 420, "#6FD8B4", 3); foco((0, -7, -6), (0, 0, -2), 160, "#FFFFFF", 4); foco((5, 5, 6), (0, 0, 1), 520, "#FFE6C4", 3)
    giro = lambda a, d, z: (d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), z)
    rinde("adn", [giro(-120 + 11 * k, 9.2 - .32 * k, 3.2 - .85 * k) for k in range(9)], [(-.25, 0, 1.6 - .5 * k) for k in range(9)], [38], 17, luces=6)
    rinde("adn2", [giro(20 + 9 * k, 5.0 + .5 * k, -1.2 + .8 * k) for k in range(5)], [(0, 0, -.6 + .35 * k) for k in range(5)], [40], 7, luces=6)


# ------------------------------------------------------------------ obsidiana y espectrómetro
def lasca(caras, sem, col="#15191B", esc=(1, 1, 1)):
    """volumen tallado: una esfera recortada por planos con ondas concoideas"""
    import bmesh
    r = random.Random(sem); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); pl = [(Vector(n).normalized(), d) for n, d in caras]; org = [(p[0], Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))) for p in pl]
    for v in bm.verts:
        u = v.co.normalized(); t, j = 1.0, -1
        for i, (n, d) in enumerate(pl):
            c = u.dot(n)
            if c > 1e-4 and d / c < t: t, j = d / c, i
        q = u * t
        if j >= 0: n, w = org[j]; k = (q - (n * pl[j][1] + (w - n * w.dot(n)).normalized() * .9)).length; q = q - n * (.012 * math.sin(k * 26) * math.exp(-k * .9) + .05 * (1 - min(1, k / 1.6)) ** 2)
        v.co = Vector((q.x * esc[0], q.y * esc[1], q.z * esc[2]))
    me = bpy.data.meshes.new("lasca"); bm.to_mesh(me); bm.free(); m = Mat("obsidiana"); m.pon(color=hexa(col), rug=.13, espec=.8); m.relieve(m.ruido(26, 3), .05, .01); me.materials.append(m.m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return me

def obsidiana():
    limpia(); cielo(20, 40, nubes=0, sol=0, cenit="#14262B", horizonte="#070B0C", difuso=.45); o = Obra(); mesa = liso("#1A2326", .34, 0, .05); gris = liso("#C9CBC7", .35, 0, .03); neg = liso("#1B1F22", .4, 0, .05); jade = luz("#63E0B8", 3.2)
    o.caja(0, 0, -.2, 40, 40, .2, mesa); o.cil(0, 0, 0, 1.75, .16, neg, n=80); o.cil(0, 0, .16, 1.62, .05, liso("#23292C", .5), n=80)
    r = random.Random(2)
    for k in range(6): a = 1.2 + k * .52; q = lasca([((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)), r.uniform(.3, .7)) for _ in range(9)] + [((0, 0, -1), .25), ((0, 0, 1), .25)], 20 + k, esc=(.62, .42, .8)); pon(q, 4.4 * math.cos(a), 3.0 * math.sin(a) + .8, .2, r.uniform(.7, 1.05), r.random() * 6)
    nuc = lasca([((math.cos(k * 2 * pi / 13 + .16 * r.random()), math.sin(k * 2 * pi / 13), -.17), r.uniform(.47, .56)) for k in range(13)] + [((0, .05, 1), .80), ((0, 0, -1), .97)], 5, esc=(1.12, 1.12, 1.75)); pon(nuc, 0, 0, 1.95, 1, .3); o.cil(0, 0, .2, .62, .34, neg, .5, 48)
    # cabezal del equipo de fluorescencia de rayos X
    o.tubo((2.05, -.75, 2.55), (.92, -.34, 2.02), .34, neg, .20, 40); o.tubo((2.0, -.73, 2.53), (3.7, -1.35, 3.32), .62, gris, .62, 48); o.tubo((3.6, -1.31, 3.27), (6.2, -2.26, 4.48), .8, gris, .86, 48); o.tubo((2.02, -.74, 2.535), (2.12, -.775, 2.58), .66, jade, .66, 48); o.tubo((3.55, -1.3, 3.25), (3.66, -1.335, 3.30), .82, neg, .82, 48)
    o.caja(-3.4, 2.6, 0, .9, .12, .62, gris); o.cierra(); foco((-4, -5, 6), (0, 0, 1.6), 420, "#FFE0B0", 2.2); foco((4, 5, 5), (0, 0, 1.5), 700, "#7FD2F2", 3); foco((0, -9, 2.5), (0, 0, 1.4), 60, "#FFFFFF", 5); foco((.62, -.24, 1.95), None, 10, "#8FE4FF", .05, "POINT")
    # paneles de luz fuera de cuadro: dan los reflejos que dibujan las aristas
    q = Obra(); q.caja(-6.5, -1.5, .6, .1, 1.5, 6.5, luz("#FFF1DA", 7)); q.caja(-4.8, 5.5, .5, 2.2, .1, 6.5, luz("#BFE9F5", 5)); q.caja(6.8, 1.6, .2, .1, .9, 6.5, luz("#6FD0F0", 8)); q.caja(3.4, -8.5, 1.2, .8, .1, 5, luz("#FFFFFF", 4)); q.caja(9.0, 4.5, .5, .1, 1.6, 6, luz("#63E0B8", 5)); q.caja(-3.2, -10.5, 0, 2.6, .1, 9, luz("#F2E6D2", 1.6)); q.caja(1.2, -11, -.2, 1.2, .1, 9, luz("#CFE9F2", 2.2)); q.caja(6.5, -7.5, 0, 1.6, .1, 9, luz("#9FD6EA", 1.8)); q.cierra()
    rinde("obsidiana", [(-3.9, -7.2, 3.6), (-2.6, -7.0, 3.1), (-1.2, -6.8, 2.7)], [(.55, 0, 1.75), (.55, 0, 1.75), (.5, 0, 1.78)], [38, 36, 34], 6, luces=7)


# ------------------------------------------------------------------ museo virtual con escaneos reales
def pieza(nombre, x, y, z, alto, g=0.):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(RAIZ / f"blender/escaneos/{nombre}.glb")); n = [q for q in bpy.data.objects if q not in antes]; bpy.context.view_layer.update(); P = [q.matrix_world @ Vector(c) for q in n if q.type == "MESH" for c in q.bound_box]; a = Vector([min(p[i] for p in P) for i in range(3)]); b = Vector([max(p[i] for p in P) for i in range(3)]); e = alto / (b.z - a.z); raiz = [q for q in n if q.parent is None]
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(g, 4, "Z") @ Matrix.Scale(e, 4) @ Matrix.Translation((-(a.x + b.x) / 2, -(a.y + b.y) / 2, -a.z))
    for q in raiz: q.matrix_world = M @ q.matrix_world
    return e

def galeria():
    limpia(); cielo(20, 40, nubes=0, sol=0, cenit="#0C1719", horizonte="#080C0D", difuso=.5); o = Obra(); piso = liso("#1A2123", .2, 0, .04); muro = liso("#33413F", .8); ped = liso("#1D2527", .5, 0, .03); fil = luz("#58D8B0", 4.5); filz = luz("#6FC4F0", 3.5)
    o.caja(0, 8, -.2, 14, 40, .2, piso); o.caja(-5.2, 8, 0, .3, 40, 7, muro); o.caja(5.2, 8, 0, .3, 40, 7, muro); o.caja(0, 24, 0, 11, .3, 7, muro)
    for k in range(7): y = -2 + k * 4; o.caja(-5.02, y, 0, .05, .05, 7, filz); o.caja(5.02, y, 0, .05, .05, 7, filz)
    L_ = [("nayarit", -1.15, .8, 1.35, .5), ("vaso_maya", 1.2, 2.5, .95, 0), ("urnazapoteca", -1.2, 4.6, 1.5, .4), ("huasteca", 1.45, 6.6, 1.9, -.4), ("perrocolima", -1.6, 8.6, 1.1, .9), ("olmeca", .5, 12.2, 2.9, -.12)]
    for n, x, y, al, g in L_:
        w = 1.25 if n != "olmeca" else 2.6; zb = 1.05 if n not in ("olmeca", "huasteca") else .5; o.caja(x, y, 0, w, w, zb, ped); o.caja(x, y, zb, w * 1.02, w * 1.02, .03, fil); o.caja(x, y, zb + .02, w * .97, w * .97, .02, ped)
        try: pieza(n, x, y, zb + .04, al, g)
        except Exception as e: print("ERR pieza", n, e)
        foco((x * .3, y - 2.2, 5.2), (x, y, zb + al * .5), 520 if n != "olmeca" else 420, "#FFE1B4", .7, "SPOT", 44); foco((x * 2.2, y + 1.6, 3.4), (x, y, zb + al * .5), 110, "#7FCDEE", 1)
    for k in range(6): y = -1 + k * 4; o.caja(0, y, 6.6, 7.5, .5, .08, luz("#CFE6E2", 2.6)); foco((-4.2 if k % 2 else 4.2, y, .5), (-5.1 if k % 2 else 5.1, y, 4), 90, "#58D8B0", 1.2)
    o.caja(0, 8, 6.9, 11, 40, .2, muro); o.cierra(); rinde("galeria", [(.5, -4.2, 2.15), (.3, -2.6, 2.1), (.05, -1.0, 2.05)], [(-.05, 5, 1.75), (-.05, 7, 1.75), (.1, 9, 1.8)], [44, 45, 46], 5, luces=6)


# ------------------------------------------------------------------ videojuego educativo (diseño original)
def juego():
    """diorama de baja poligonización: una ruta de intercambio entre regiones"""
    limpia(); cielo(48, 140, nubes=0, sol=3.6, color_sol="#FFE7C4", cenit="#8FB9C9", horizonte="#E9DCC0", difuso=.75); o = Obra(); r = random.Random(12); f = lambda c: liso(c, .8, 0, .06); T = 2.; N = 11; cam = {}
    ruta = [(0, 1), (1, 1), (2, 1), (2, 2), (3, 2), (4, 2), (4, 3), (4, 4), (5, 4), (6, 4), (6, 5), (6, 6), (7, 6), (8, 6), (8, 7), (8, 8), (9, 8), (10, 8)]; alt = {}
    for i in range(N):
        for j in range(N):
            agua_ = abs((i - j * .55) - 6.6 - .8 * math.sin(j)) < .55 and (i, j) not in ruta; seco = i + j < 9; h = .5 if agua_ else 1 + (0 if (i, j) in ruta else round(max(0, (ruido2(np.float64(i * .55 + 3), np.float64(j * .55 + 8), 3) - .5) * 7)) * .5); alt[i, j] = h
            o.caja(i * T, j * T, -1.2, T * .985, T * .985, h + 1.2 - .25, f("#7A5637" if seco else "#5C4630")); o.caja(i * T, j * T, h - .25, T * .985, T * .985, .25, f("#3C8FA6") if agua_ else f("#D8B77A") if (i, j) in ruta else f(r.choice(["#C99C5E", "#BF9155", "#D1A868"])) if seco else f(r.choice(["#5E8B4A", "#6C9A50", "#4F7D45"])))
            if (i, j) in ruta or agua_: continue
            q = r.random(); x, y = i * T, j * T
            if seco and q < .22:
                o.cil(x, y, h, .14, 1.2, f("#3F7A4E"), n=7, suave=False); o.cil(x + .34, y, h + .55, .1, .5, f("#3F7A4E"), n=7, suave=False); o.tubo((x, y, h + .55), (x + .34, y, h + .58), .09, f("#3F7A4E"), n=6)
            elif not seco and q < .42:
                o.cil(x, y, h, .12, .6, f("#6A4A2C"), n=6, suave=False); o.cil(x, y, h + .5, .72, 1.0, f("#3E6E3A"), .05, 7, False); o.cil(x, y, h + 1.1, .52, .9, f("#4B8045"), .03, 7, False)
            elif not seco and q < .60:
                for a in (-.5, 0, .5):
                    for b in (-.5, 0, .5): o.cil(x + a, y + b, h, .05, .7, f("#7FA648"), .03, 5, False); o.cil(x + a, y + b, h + .42, .09, .22, f("#E3B84A"), .03, 6, False)
    ado, som = f("#CFA06B"), f("#5B3A22")                                                       # pueblo de adobe, inspirado en Paquimé
    for (x, y, a, b, h) in ((1.6, 5.2, 3.2, 2.6, 1.5), (.8, 5.6, 1.8, 1.8, 2.8), (3.0, 6.4, 1.8, 2.2, 1.9), (1.4, 7.6, 2.6, 1.6, 2.2)):
        z = 1; o.caja(x, y, z, a, b, h, ado); o.caja(x, y, z + h, a * 1.02, b * 1.02, .12, f("#B98955")); o.caja(x + .3, y - b / 2, z + .1, .34, .06, .8, som); o.caja(x - .5, y - b / 2, z + h * .62, .22, .06, .26, som)
    cx, cy = 12.2, 5.0; z = 1                                                                     # basamento circular, inspirado en Guachimontones
    for k in range(5): o.cil(cx + 1.8, cy - .8, z + .42 * k, 2.1 - .38 * k, .42, f("#B9A27C" if k % 2 else "#A68E68"), n=30, suave=False)
    for k in range(4): z = 1.0 + .55 * k; o.caja(17.0, 12.6, z, 4.2 - .8 * k, 4.2 - .8 * k, .5, f("#A8503A")); o.caja(17.0, 12.6, z + .5, 4.3 - .8 * k, 4.3 - .8 * k, .07, f("#E7D7B4"))   # talud-tablero estilizado
    o.caja(17, 12.6, 3.25, 1, 1, .8, f("#E7D7B4")); o.caja(17, 12.6, 4.05, 1.15, 1.15, .18, f("#A8503A"))
    px, py = 4.15 * T, 3.15 * T; h = 1                                                              # la protagonista, con carga a la espalda
    o.cil(px - .13, py, h, .09, .36, f("#7B4B30"), n=8); o.cil(px + .13, py, h, .09, .36, f("#7B4B30"), n=8); o.cil(px, py, h + .3, .34, .72, f("#2E9C86"), .2, 10, False); o.esfera(px, py, h + 1.26, .27, f("#8A5636"), n=14, m=10); o.esfera(px, py + .05, h + 1.32, .28, f("#1D1512"), sz=.92, n=14, m=10, z0=.42); o.caja(px, py + .33, h + .5, .5, .34, .62, f("#C9964E")); o.tubo((px - .2, py + .2, h + 1.1), (px, py - .24, h + 1.4), .03, f("#E8D9B8"))
    for (i, j, c) in ((6, 5, "#0E1214"), (8, 7, "#36B08A"), (2, 1, "#E07F5A")): x, y = i * T, j * T; o.esfera(x, y, 2.0, .26, liso(c, .15, 0, .02), sz=1.35, n=6, m=4); o.cil(x, y, 1.02, .6, .04, luz("#FFDF8A", 2.4), n=30)
    o.cierra(); g = lambda a, d, z: (10 + d * math.cos(math.radians(a)), 9 + d * math.sin(math.radians(a)), z); rinde("juego", [g(-128, 46, 31), g(-122, 42, 29), g(-116, 38, 27)], [(9.6, 8.4, 0), (9.3, 7.6, .5), (9.0, 7.0, .8)], [31, 29, 27], 5)


def teo_foto():
    """reconstrucción vista desde el punto exacto de la fotografía de B. Mücke: la posición sale de los cuerpos de la pirámide (data/pose_foto.json)"""
    import json, numpy as np; from mathutils import Matrix, Vector; from pathlib import Path
    ciudad(); J = json.load(open(Path(__file__).parents[1] / "data/pose_foto.json")); zp = J["zp"]; o = Obra(); r = random.Random(9); rj, cal, piso = estuco(ROJO, "#4C1D15", .65, .3), estuco(CAL, "#8A7858", .6, .5), estuco("#BBA988", "#7A6A50", .85, .12)
    # la plaza de la Luna está más alta que la base de la Pirámide del Sol: se levanta el piso y se colocan las cuatro plataformas medidas en la foto
    o.caja(20, 660, zp - 4, 300, 190, 4, piso)
    lado = dict(A=pi / 2 * 1, L=pi / 2 * 1, B=0, C=0)
    for n, (x, y, g, wb, db, wt, dt, h) in J["plat"].items():
        wt, dt = (min(wt, 9.2), min(dt, 9.2)) if n != "C" else (8.2, 8.2); wb, db = (wb, db) if n != "C" else (11.7, 11.2); m = 4; hh = h / m; c, s_ = math.cos(g), math.sin(g)
        for k in range(m): u = k / m; talud_tablero(o, x, y, zp + k * hh, 2 * (wb + (wt - wb) * u), 2 * (db + (dt - db) * u), hh, rj, cal, rj, g=g)
        if lado[n]:   # escalinata hacia el oeste, a la derecha en la foto
            o.escalera(x - c * (wt - .5), y - s_ * (wt - .5), zp, 8, wb - wt + 3.2, h, cal, g=g - pi / 2, alfarda=rj, wa=1.2); templo(o, x + c * 1.5, y + s_ * 1.5, zp + h, 8.6, g - pi / 2, 4.4)
        else: e = 2.3 if n == "B" else 0; o.escalera(x + c * e - s_ * (dt - .5), y + s_ * e + c * (dt - .5), zp, 6.3, db - dt + 3.2, h, cal, g=g + pi, alfarda=rj, wa=1.2); templo(o, x + c * e + s_ * 2, y + s_ * e - c * 2, zp + h, 8.6, g + pi, 4.4)
    o.cierra(); gente(70, lambda q: (lambda a, b: (a, b))(q.uniform(-8, 38), q.uniform(588, 640)), z=lambda x, y: zp, sem=12)
    x, y, z, yaw, pit, rol, f = J["pose"]; fw = np.array([math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit)]); rt = np.cross(fw, [0, 0, 1]); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); c, s_ = math.cos(rol), math.sin(rol); rt, up = c * rt + s_ * up, -s_ * rt + c * up
    (CLAVES / "teo_foto").mkdir(parents=True, exist_ok=True); (CLAVES / "teo_foto/k_0.exr").touch(); sc = bpy.context.scene; graba("teo_foto", [(x, y, z)], [(x + fw[0], y + fw[1], z + fw[2])], [20], 1); R_ = sc.render; cam = sc.camera; cam.matrix_world = Matrix(((rt[0], up[0], -fw[0], x), (rt[1], up[1], -fw[1], y), (rt[2], up[2], -fw[2], z), (0, 0, 0, 1)))
    k = float(os.environ.get("K", 2.4)); R_.resolution_x, R_.resolution_y = round(1600 * k), round(900 * k); cam.data.sensor_fit = "HORIZONTAL"; cam.data.angle = 2 * math.atan(800 / (f * 1000)); R_.use_border = True; R_.use_crop_to_border = True; R_.border_min_x, R_.border_max_x, R_.border_min_y, R_.border_max_y = .44, .79, 0, 1
    t = time.time(); R_.filepath = str(CLAVES / "teo_foto/k_0.exr"); bpy.ops.render.render(write_still=True); json.dump(dict(x0=.44, x1=.79, k=k), open(CLAVES / "teo_foto/recorte.json", "w")); print(f"[teo_foto] {time.time() - t:.0f}s", flush=True)

if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
