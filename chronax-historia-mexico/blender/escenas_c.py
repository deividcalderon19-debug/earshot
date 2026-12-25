"""Reconstrucciones de los actos III a V. Uso: python blender/escenas_c.py <escena> [<escena> …]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenas_b import *


def sala(o, ancho, largo, alto, c, zocalo, piso, vanos=5, techo=None):
    """habitación con ventanas altas a la izquierda"""
    o.caja(0, 0, -.3, ancho, largo, .3, piso); o.caja(0, largo / 2 + .3, 0, ancho + 1, .6, alto, c); o.caja(ancho / 2 + .3, 0, 0, .6, largo, alto, c)
    for k in range(vanos):
        y = -largo / 2 + (k + .5) * largo / vanos; w = largo / vanos; o.arco(0, 0, 0, w * .42, alto * .82, w, .7, c, pi / 2, .55, cx=-ancho / 2 - .35, cy=y); o.caja(-ancho / 2 - .35, y, alto * .82, .7, w, alto * .18, c)
        ma = madera("#4A2E1A", "#22140A")
        for q in (-1, 1): o.caja(-ancho / 2 + .2, y + q * w * .24, .1, .1, w * .07, alto * .62, estuco("#7A2E26", "#4A1A16", .3, 2))
        o.caja(-ancho / 2 - .4, y, 0, .08, .08, alto * .7, ma); o.caja(-ancho / 2 - .4, y, alto * .36, .08, w * .42, .08, ma)
    for y in (largo / 2 - .05,): o.caja(0, y, 0, ancho, .12, 1.1, zocalo)
    o.caja(ancho / 2 - .05, 0, 0, .12, largo, 1.1, zocalo); t = techo or madera("#5A3C24", "#2E1D10"); n = int(largo / 1.1)
    for k in range(n): o.caja(0, -largo / 2 + (k + .5) * largo / n, alto - .3, ancho, .3, .36, t)
    o.caja(0, 0, alto + .05, ancho + 1.4, largo + 1.2, .2, t)


def silla(o, x, y, g, mat, tap):
    c, s = math.cos(g), math.sin(g); L = lambda u, v: (x + c * u - s * v, y + s * u + c * v)
    o.caja(x, y, .45, .55, .52, .1, tap, g=g); px, py = L(0, .26); o.caja(px, py, .5, .55, .07, .75, mat, g=g)
    for u in (-.23, .23):
        for v in (-.22, .22): px, py = L(u, v); o.caja(px, py, 0, .06, .06, .46, mat, g=g)


def cabildo():
    """junta de autoridades en 1808; mobiliario y rostros genéricos"""
    limpia(); cielo(30, 292, nubes=.4, fuerza=.10, sol=9, color_sol="#FFD9A0", cenit="#8FB0C8", horizonte="#F0E4CC"); r = random.Random(41); o = Obra(); c = estuco("#CDBB98", "#A08C66", .5, .7); ma = madera("#4E2F1A", "#23140A", 1, .4); tap = liso("#7A1F1C", .8); oro = metal("#C99A45", .35)
    sala(o, 10, 15, 6.4, c, madera("#4A2E1A", "#24150B"), estuco("#8A5A40", "#5A3826", .6, 1.2, .5), 4)
    o.caja(.4, .6, .78, 2.6, 8.4, .1, liso("#7C2420", .75)); [o.caja(.4 + sx * 1.1, .6 + sy * 3.8, 0, .16, .16, .78, ma) for sx in (-1, 1) for sy in (-1, 0, 1)]; o.caja(.4, .6, .35, 2.64, 8.44, .44, liso("#7C2420", .75))
    for k in range(18): x, y = .4 + r.uniform(-1, 1), .6 + r.uniform(-3.8, 3.8); o.caja(x, y, .885 + k * .0006, .24, .34, .008, estuco("#E9DCC0", None, .4, 3), g=r.random() * 3)
    for y in (-2.4, .6, 3.4): o.cil(.4, y, .88, .05, .3, oro, n=12); [o.cil(.4 + q * .16, y, 1.18, .02, .2, estuco("#EFE6D2"), n=8) for q in (-1, 0, 1)]; o.cil(.9, y + .4, .88, .06, .1, metal("#B9BCC0"), n=12)
    # dosel con retrato en penumbra
    o.caja(.4, 7.3, 1.2, 3.4, .1, 3.7, tap); o.caja(.4, 6.9, 4.9, 3.9, 1.0, .26, oro); o.caja(.4, 7.2, 2.0, 1.7, .08, 2.3, oro); o.caja(.4, 7.14, 2.1, 1.5, .06, 2.1, estuco("#4A3A2C", "#1E1612", .8, 2, .5)); o.caja(.4, 6.2, 0, 3.4, 1.8, .25, ma)
    for y in (-2.6, 1.8): o.caja(4.93, y, 2.2, .08, 1.5, 2.0, oro); o.caja(4.88, y, 2.3, .06, 1.3, 1.8, estuco("#3E3026", "#1A1410", .8, 2, .5))
    P = [(-1.5, .6 + (k - 3) * 1.18, -pi / 2) for k in range(7)] + [(2.3, .6 + (k - 3) * 1.18, pi / 2) for k in range(7)] + [(.4, 5.6, pi)]
    o.cierra(); o = Obra()
    for k, (x, y, g) in enumerate(P):
        gg = {-pi / 2: pi / 2, pi / 2: -pi / 2, pi: 0}[g]; silla(o, x + (-.1 if x < 0 else .1 if x > 1 else 0), y, gg + (0), ma, tap)
        t = r.choice(["#2A2E3A", "#4A2420", "#2E3A34", "#1E1A1A", "#5A4A34", "#3A2C40"]); pon(figura(t, "sienta" if k not in (3, 14, 9) else "pie", None, "#B98A68", None, k % 4, False, "traje"), x, y, .5 if k not in (3, 14, 9) else .02, 1.02, gg + (0))
    for x, y, g in ((-3.9, 3.8, 2), (-3.6, 4.9, 1.7), (4.0, 4.6, -1.6), (3.9, -4.4, -1.4), (-3.8, -1.4, 1.6)): pon(figura(r.choice(["#2A2E3A", "#3A2C24", "#4A2420"]), "pie", None, "#B98A68", None, 2, False, "traje"), x, y, 0, 1.02, g)
    o.cierra(); foco((3.4, -5.5, 5.2), (0, 1, 1), 150, "#FFE8CC", 3); foco((.4, 5.4, 4.6), (.4, 6, 2), 60, "#FFD9A0", .8)
    graba("cabildo", [(-1.9, -7.0, 3.2), (-.8, -6.8, 3.0), (.7, -6.6, 2.7)], [(.4, 2, 1.0), (.4, 2.6, 1.2), (.4, 3.2, 1.35)], [58, 56, 54], 5, luces=6, spp=18)


def dolores():
    """madrugada del 16 de septiembre de 1810"""
    limpia(); cielo(4, 80, nubes=.5, fuerza=.17, sol=.6, color_sol="#FFB888", cenit="#2E4E78", horizonte="#C9977A"); r = random.Random(42); f = cerros(300, 260, 420, 12); rejilla(5000, 300, f, suelo("#7A6A48", "#5E5E34", "#93805A", .6)); o = Obra(); c = piedra("#C08E72", "#A9785E", "#846050", 1.2, .55, .03); orn = estuco("#C79A7E", "#8E6A50", .5, 1.3); osc = liso("#140E0B"); p = estuco("#A8977A", "#7E6F54", .7, .4)
    o.caja(0, -22, 0, 62, 50, .4, p); [o.caja(0, -5.5 - k * .5, .4, 32 - k * 0 + k, 2 + k, .75 - k * .15, p) for k in range(5)]
    o.caja(0, 26, 0, 15, 48, 17, c); cupula(o, 0, 44, 17, 6, estuco("#B07A4C", None, .5, .5), orn, .7); z = portada(o, 0, 0, 1.1, 11, [8.5, 7.5], orn, osc, r, "estipite", 1, orn=1.2, prof=1.2); remate(o, 0, .3, z, 9.4, 4.4, orn, r, osc)
    for s in (-1, 1): torre(o, s * 9.2, 2.2, 0, 7, 17, c, orn, 2, 8.0)
    for s in (-1, 1):
        for k in range(3): casona(o, s * (28 + k * 14), 6 + k * 2, 13, 16, r.uniform(5, 6.5), r, 1)
        for k in range(4): casona(o, s * 38, -20 - k * 16, 16, 14, r.uniform(4.6, 6), r, 1)
    o.caja(0, -21, .4, 8, 8, .5, p); o.cil(0, -21, .9, .3, 4.4, c, n=12); o.caja(0, -21, 5.2, 1.6, .3, .3, c); o.caja(0, -21, 4.6, .3, .3, 1.8, c); an = luz("#FF8A2A", 5); ma = madera()
    pts = []
    for k in range(34):
        x, y = r.uniform(-20, 20), r.uniform(-35, -9)
        if abs(x) < 4.6 and abs(y + 21) < 5: continue
        o.tubo((x, y, .4), (x + .05, y, 2.5), .03, ma, n=5); o.giro(x + .05, y, 2.5, [(.035, 0), (.08, .08), (.045, .2), (.005, .32)], an, 8); pts.append((x, y))
    for s in (-1.9, 1.9): o.giro(s, -.5, 3.6, [(.05, 0), (.12, .14), (.01, .34)], an, 8); pts.append((s, -1))
    o.cierra()
    for k, (x, y) in enumerate(pts): foco((x, y - .15, 3.0), None, 60 if k < len(pts) - 2 else 120, "#FFA860", .15, "POINT")
    gente(300, rect(-24, 24, -44, -8.5, ((0, -21, 9, 9),)), CLARO + ["#8E6B45", "#6E5A45", "#B5563A"], 6, z=lambda x, y: .4, sombrero=.45, ropas=("traje", "traje", "falda", "tunica"), piel="#8C5A3C", mira=(0, 2)); pon(figura("#17130F", "pie", None, "#B98A68", "#17130F", 1, False, "falda"), 0, -3.4, 1.15, 1.06, 0); pon(figura("#2B3440", "pie", None, "#B98A68", None, 1, False, "traje"), 1.5, -3.2, 1.15, 1.05, .2); pon(figura("#4A2420", "pie", None, "#B98A68", None, 2, False, "traje"), -1.5, -3.1, 1.15, 1.05, -.2)
    bosque(120, anillo(80, 420), ("fronda", "nopal", "maguey", "seco"), f, (1, 1.8), 4)
    graba("dolores", [(-12, -46, 5.6), (-7, -44, 7.2), (-1.5, -41, 9)], [(0, 0, 7.5), (0, 0, 8.4), (0, 0, 9.6)], [48, 48, 48], 5, luces=4, spp=18)


def plaza_mayor():
    """Plaza Mayor de México hacia 1821"""
    limpia(); cielo(34, 228, nubes=.7, cenit="#457AA6", horizonte="#E2DCC8", sol=4.6); r = random.Random(43); rejilla(34000, 420, lambda X, Y: np.where(np.hypot(X, Y) < 4200, 0, sierra_cuenca(X, Y)) - .1, nieve()); o = Obra(); p = estuco("#B9A98A", "#8E7E62", .7, .25); osc = liso("#17110D"); pi_ = estuco("#B7A78C", None, .5, .7); tz = estuco("#A5634C", "#74402F", .6, .5)
    o.caja(0, 0, 0, 1500, 1500, .15, estuco("#A8987A", "#7E6F54", .7, .15)); o.caja(0, -20, .15, 236, 210, .1, p); catedral(o, -14, 86, .2, 1.0, r)
    # Palacio al oriente
    o.caja(140, -20, 0, 36, 200, 13, tz); o.caja(140, -20, 13, 37, 201, .8, pi_)
    for k in range(34):
        for z, h in ((1, 3.4), (7.6, 3.6)): o.caja(121.9, -114 + k * 5.7, z, .2, 1.8, h, osc); o.caja(121.7, -114 + k * 5.7, z + h, .5, 2.6, .35, pi_)
        o.caja(121.4, -114 + k * 5.7, 7.2, 1.2, 2.8, .2, pi_)
    for y in (-116, 76): o.caja(138, y, 0, 40, 12, 17, tz); o.caja(138, y, 17, 41, 13, .8, pi_)
    for y in (-60, -20, 20): o.caja(121.6, y, 0, .8, 5, 6, osc); o.caja(121.2, y, 0, .8, 8, 13.6, pi_) if y == -20 else None
    # Portal de Mercaderes, Ayuntamiento y Parián
    for k in range(13): casona(o, -136, -112 + k * 15, 20, 14.6, r.uniform(12, 15), r, 3); [o.arco(0, 0, 0, 3.4, 4.6, 4.8, .8, pi_, pi / 2, cx=-124.5, cy=-117 + k * 15 + q * 4.9) for q in range(3)]
    for k in range(12): casona(o, -112 + k * 20, -142, 19.4, 20, r.uniform(12, 14), r, 2); [o.arco(0, 0, 0, 3.4, 4.6, 4.8, .8, pi_, 0, cx=-118 + k * 20 + q * 5, cy=-130.8) for q in range(4)]
    o.caja(-70, -62, .1, 74, 82, 8, estuco("#C9A07A", None, .6, .5)); o.caja(-70, -62, 8.1, 75, 83, .5, pi_); o.caja(-70, -62, 8.2, 44, 52, .5, p)
    for k in range(13): o.caja(-104 + k * 5.6, -103.2, .3, 2.2, .3, 3.6, osc); o.caja(-32.8, -100 + k * 6.2, .3, .3, 2.2, 3.6, osc)
    # elipse de la plaza (1796): balaustrada
    for k in range(120): a = 2 * pi * k / 120; o.caja(50 + 52 * math.cos(a), -38 + 42 * math.sin(a), .2, 1.1, .5, 1.1, pi_, g=a + pi / 2)
    o.caja(50, -38, .2, 9, 14, 1.2, pi_); 
    for i in range(-11, 12):
        for j in range(-8, 17):
            x, y = i * 52, j * 50 + 20
            if abs(x) < 165 and -160 < y < 200: continue
            casona(o, x, y, 44, 42, r.uniform(8, 14), r, 2) if np.hypot(x, y - 100) < 330 else o.caja(x, y, 0, 44, 42, r.uniform(8, 14), estuco(r.choice(["#D8C6A4", "#C98E6A", "#E3D8C0", "#B9785A", "#D2B98C"]), None, .5, .4))
            if r.random() < .55: o.caja(x, y, 8, 20, 18, 7, osc) if False else None
    for x, y in ((-260, 230), (230, 330), (-420, 60), (330, 160), (60, 460), (-160, 480)): o.caja(x, y, 0, 18, 50, 20, estuco("#C9B493", None, .5, .4)); cupula(o, x, y + 10, 20, 7, estuco("#B07A4C", None, .5, .4), pi_); torre(o, x - 9, y - 22, 0, 7, 21, estuco("#C9B493", None, .5, .4), pi_, 1)
    for k in range(9): carreta(o, r.uniform(-20, 110), r.uniform(-120, 30), r.random() * 6)
    o.cierra(); gente(330, rect(-24, 112, -124, 56, ((50, -38, 14, 18),)), CLARO + OSC + ["#B5563A", "#3E6460"], 6, z=lambda x, y: .25, sombrero=.5, ropas=("traje", "falda", "traje", "tunica"), piel="#9A6848")
    graba("plaza_mayor", [(70, -92, 34), (52, -94, 28), (30, -92, 23)], [(-12, 60, 16), (-12, 66, 18), (-11, 72, 20)], [46, 45, 44], 4)


def congreso():
    """sesión del Congreso Constituyente de 1823-1824 en una nave adaptada como salón"""
    limpia(); cielo(34, 288, nubes=.4, fuerza=.10, sol=9, color_sol="#FFE2B8", cenit="#8FB0C8", horizonte="#F0E4CC"); r = random.Random(44); o = Obra(); c = estuco("#D8CBB0", "#A89A7C", .45, .6); pi_ = estuco("#B49C7C", None, .5, .8); ma = madera("#5A3820", "#2A180C", 1, .4); pa = liso("#2F4A3C", .8); oro = metal("#C99A45", .35)
    L, A = 34, 13; o.caja(0, 0, -.3, A, L, .3, estuco("#9A7A5C", "#5E4632", .6, 1, .5)); o.caja(0, L / 2, 0, A + 2, 1, 16, c)
    for s in (-1, 1):
        for k in range(6):
            y = -L / 2 + (k + .5) * L / 6; w = L / 6; X = s * (A / 2 + .4); o.caja(X, y, 0, .8, w, 6.2, c); o.arco(0, 0, 0, w * .4, 4.2, w, .8, c, pi / 2, cx=X, cy=y) if False else None
            pts = w; o.caja(X, y - w * .38, 6.2, .8, w * .24, 3.6, c); o.caja(X, y + w * .38, 6.2, .8, w * .24, 3.6, c); o.caja(X, y, 9.8, .8, w, 1.2, c); o.caja(s * (A / 2 - .1), y - w / 2, 0, .7, .9, 10, pi_); cornisa(o, s * (A / 2 - .1), y - w / 2, 10, .7, 1.0, .8, pi_)
            for q in (-1, 0, 1): o.caja(X, y + q * w * .13, 6.2, .1, .08, 3.6, ma)
    n = 20; vs = []
    for i in range(31):
        for j in range(n + 1): a = pi * j / n; vs.append((A / 2 * 1.04 * math.cos(a), -L / 2 + L * i / 30, 10.8 + 4.4 * math.sin(a)))
    o.malla(vs, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(30) for j in range(n)], c, True)
    for k in range(7):
        y = -L / 2 + k * L / 6
        for j in range(n): a, b = pi * j / n, pi * (j + 1) / n; o.tubo((A / 2 * math.cos(a), y, 10.8 + 4.2 * math.sin(a)), (A / 2 * math.cos(b), y, 10.8 + 4.2 * math.sin(b)), .3, pi_, n=6)
    # tribuna, dosel y gradas enfrentadas
    o.caja(0, 13.4, 0, 8, 5, .9, ma); o.caja(0, 12.2, .9, 4.4, 1.1, .95, ma); o.caja(0, 12.2, 1.85, 4.7, 1.4, .08, pa); o.caja(0, 15.6, .9, 4.4, .1, 5.4, liso("#6E1F1C", .8)); o.caja(0, 15.0, 6.3, 5, 1.5, .4, oro); o.esfera(0, 15.3, 4.4, .8, oro, 1, .15, 1, 24, 14); o.tronco(0, 8.9, 0, 1.4, 1.1, 1.2, ma, 1.2, .9); pon(figura("#2A2626", "pie", None, "#B98A68", None, 1, False, "traje"), 0, 9.7, .2, 1.04, 0)
    for s in (-1, 1):
        for f in range(3):
            X = s * (2.5 + f * 1.25); o.caja(X + s * .2, -1.5, 0, 1.25, 19, .28 * (f + 1), ma); 
            for k in range(3): o.caja(X + s * .45, -7.6 + k * 6.1, .28 * (f + 1) + .42, .5, 5.4, .08, pa); o.caja(X + s * .72, -7.6 + k * 6.1, .28 * (f + 1), .08, 5.4, 1.05, ma)
            for k in range(20):
                if r.random() < .13 or k in (6, 13): continue
                pon(figura(r.choice(["#2A2626", "#2B3440", "#3A2C24", "#1E1A1A", "#46382C", "#2F3A34"]), "sienta" if r.random() < .93 else "pie", None, r.choice(["#B98A68", "#A9744F"]), None, r.randrange(5), False, "traje"), X + s * .4, -10.3 + k * .93, .28 * (f + 1) + .5 if True else 0, 1.02, -s * pi / 2 * 1 + r.uniform(-.3, .3) + (0))
    for x in (-1.2, 0, 1.2): silla(o, x, 13.2, 0, ma, pa); pon(figura("#2A2626", "sienta", None, "#B98A68", None, 2, False, "traje"), x, 13.2, 1.4, 1.02, 0)
    for y in (-6, 3): o.tubo((0, y, 15), (0, y, 8.6), .03, oro, n=5); o.giro(0, y, 8, [(.1, 0), (.5, .2), (.12, .6)], oro, 14); [(o.tubo((0, y, 8.2), (1.2 * math.cos(a), y + 1.2 * math.sin(a), 8.3), .03, oro, n=5), o.cil(1.2 * math.cos(a), y + 1.2 * math.sin(a), 8.3, .035, .26, estuco("#EFE6D2"), n=8), o.giro(1.2 * math.cos(a), y + 1.2 * math.sin(a), 8.57, [(.015, 0), (.035, .05), (.004, .14)], luz("#FFC878", 20), 7)) for a in np.linspace(0, 2 * pi, 11)[:-1]]
    o.cierra(); foco((0, -14, 9), (0, 4, 1), 900, "#FFE8CC", 4); foco((0, 9, 9), (0, 13, 2), 220, "#FFD9A0", 1.5)
    graba("congreso", [(-1.6, -15.6, 5.6), (-.8, -14.4, 5.0), (.3, -13, 4.3)], [(0, 4, 2.4), (0, 5, 2.5), (0, 6, 2.6)], [58, 56, 54], 5, luces=6, spp=18)


def constituyente():
    """sesión en el Teatro Iturbide de Querétaro, 1916-1917; decoración simplificada"""
    limpia(); cielo(0, 0, nubes=0, sol=0, fuerza=.006, cenit="#4A4038", horizonte="#241C16"); r = random.Random(45); o = Obra(); cr = estuco("#D9CDB4", "#A89A7C", .4, .8); oro = metal("#C99A45", .35); ro = liso("#6E1F1C", .8); ma = madera("#4E2F1A", "#23140A", 1, .4); osc = liso("#1A1210"); ll = luz("#FFD08A", 16)
    R = 9.5; o.caja(0, 0, -.3, 40, 40, .3, madera("#5A3A22", "#2E1D10"))
    N = 25  # herradura abierta hacia +Y (escenario)
    ang = [pi + .28 + (pi - .56) * i / (N - 1) for i in range(N)]
    for piso in range(4):
        z = .9 + piso * 2.9
        for i in range(N - 1):
            a, b = ang[i], ang[i + 1]; m = (a + b) / 2; w = 2 * R * math.sin((b - a) / 2) * 1.02; x, y = R * math.cos(m), R * math.sin(m) * 1.15; g = m + pi / 2
            o.tronco(x, y, z, w, .3, .95, cr, g=g); o.tronco(x * .985, y * .985, z + .82, w, .34, .14, ro, g=g); o.tronco(x * .98, y * .98, z + .25, w * .7, .1, .36, oro, g=g); o.tronco(x * 1.12, y * 1.12, z - .12, w * 1.15, 2.2, .14, cr, g=g); o.tronco(x * 1.24, y * 1.24, z, w * 1.3, .2, 2.8, ro if piso < 3 else osc, g=g)
            xa, ya = R * 1.01 * math.cos(a), R * 1.01 * math.sin(a) * 1.15; o.cil(xa, ya, z + .95, .09, 1.9, oro, n=10); o.giro(xa * .97, ya * .97, z + 1.0, [(.02, 0), (.09, .08), (.09, .2), (.02, .28)], ll, 10)
            for q in range(2):
                if r.random() < .75: u = a + (b - a) * (.3 + .4 * q); pon(figura(r.choice(["#2A2626", "#5A4A34", "#46382C", "#8E8470", "#3A2C24"]), "sienta", None, "#A9744F", None, r.randrange(4), r.random() < .15, "traje"), R * 1.09 * math.cos(u), R * 1.09 * math.sin(u) * 1.15, z + .45, 1.0, u - pi / 2)
    o.cil(0, 0, 12.6, 13, .3, cr, n=60); 
    for f in range(9):
        for k in range(16):
            x = (k - 7.5) * .92; y = -7.4 + f * 1.35
            if abs(x) < .8 or math.hypot(x, y / 1.15) > 8.2: continue
            silla(o, x, y, pi, ma, ro)
            if r.random() < .93: pon(figura(r.choice(["#2A2626", "#5A4A34", "#46382C", "#8E8470", "#3A2C24", "#6E6450", "#2B3440"]), "sienta" if r.random() < .94 else "pie", None, "#A9744F", None, r.randrange(5), False, "traje"), x, y, .5, 1.0, pi + r.uniform(-.25, .25))
    # escenario con presídium
    o.caja(0, 13.2, 0, 24, 9, 1.2, ma); o.caja(0, 17.5, 0, 26, .4, 13, liso("#5A2420", .8))
    for s in (-1, 1): o.caja(s * 9.6, 9.4, 0, 3.2, 1, 12.6, cr); o.caja(s * 8.3, 9.0, 0, .7, .6, 11, oro); [o.tubo((s * (7.9 - k * .16), 9.7, 1.2), (s * (7.9 - k * .3), 9.7, 11), .16, ro, n=8) for k in range(7)]
    o.caja(0, 9.3, 10.6, 20, 1, 2, cr); o.caja(0, 8.8, 10.8, 17, .3, .5, oro); o.caja(0, 13, 1.2, 7.4, 1.3, .95, ma); o.caja(0, 12.9, 2.15, 7.7, 1.6, .07, liso("#2F4A3C", .8)); o.tronco(4.8, 10.6, 1.2, 1.0, .8, 1.15, ma); pon(figura("#2A2626", "pie", None, "#A9744F", None, 1, False, "traje"), 4.8, 11.4, 1.25, 1.04, 0)
    for k in range(7): silla(o, -3 + k, 14, 0, ma, ro); pon(figura(r.choice(["#2A2626", "#46382C"]), "sienta", None, "#A9744F", None, k % 4, False, "traje"), -3 + k, 14, 1.72, 1.02, 0)
    for q, c in ((-2.2, "#1F6B45"), (0, "#EDE6D6"), (2.2, "#9E2B25")): o.caja(q, 17.2, 4.4, 2.2, .06, 4.6, liso(c, .85))
    o.tubo((0, 17.16, 6.7), (0, 17.1, 6.7), .62, liso("#6E5A34", .7), n=24); o.tubo((0, 12.6, 0), (0, 12.6, .01), .01, oro)
    o.tubo((0, 0, 12.6), (0, 0, 9.4), .04, oro, n=6)
    for rr, z, n in ((1.8, 9.2, 18), (1.1, 9.9, 12)): [(o.giro(rr * math.cos(a), rr * math.sin(a), z, [(.02, 0), (.08, .08), (.08, .18), (.02, .26)], ll, 9), o.tubo((0, 0, z + .2), (rr * math.cos(a), rr * math.sin(a), z), .025, oro, n=5)) for a in np.linspace(0, 2 * pi, n + 1)[:-1]]
    o.cierra(); foco((0, 0, 9), None, 1700, "#FFD9A0", .8, "POINT"); foco((0, 7.5, 9.4), (0, 13, 2), 700, "#FFE8CC", 2); foco((0, -9, 11), (0, 4, 0), 260, "#FFE0B8", 4)
    graba("constituyente", [(-2.4, -10.2, 7.4), (-1.0, -9.6, 6.4), (.8, -8.8, 5.4)], [(0, 7, 2.4), (0, 8, 2.8), (0, 9, 3.2)], [62, 60, 57], 5, luces=5, spp=18)


def chapultepec():
    limpia(); cielo(24, 238, nubes=.75, cenit="#44739A", horizonte="#EAD6B0", sol=4.7, color_sol="#FFDDB0"); r = random.Random(46)
    def f(X, Y): return 46 * np.exp(-(np.maximum(np.hypot(X / 1.35, Y) - 34, 0) / 46) ** 1.6) * (1 + .10 * (ruido2(X / 26, Y / 26, 4) - .5)) + np.where(np.hypot(X, Y) > 4200, sierra_cuenca(X, Y), 0)
    rejilla(34000, 300, lambda X, Y: np.where(np.hypot(X, Y) < 4200, -2, sierra_cuenca(X, Y)), nieve()); rejilla(1500, 480, f, suelo("#7A7046", "#55652E", "#8E8054", 1)); rejilla(420, 300, lambda X, Y: f(X, Y) + .25 + 1.2 * (ruido2(X / 7, Y / 7, 5) - .5) * (np.hypot(X, Y) < 110) - 1.0 * (np.hypot(X, Y) > 105), roca("#7E6E58", "#4E4436", 1)); o = Obra(); c = estuco("#E0D3B8", "#B09F7E", .45, .5); g_ = piedra("#A89880", "#8E7E68", "#6A5C4A", 1.4, .6, .03); osc = liso("#1C1614"); z = 45.5
    o.caja(0, 0, 30, 96, 44, 16, g_); o.caja(0, 0, z, 97, 45, .8, c)
    for k in range(40):
        for y in (-22.4, 22.4): o.caja(-47 + k * 2.4, y, z + .8, .5, .4, 1.0, c)
    o.caja(0, -22.4, z + 1.7, 96, .5, .22, c)
    # Colegio a la derecha, Alcázar a la izquierda, torre al centro
    o.caja(16, 3, z, 56, 26, 7, c); o.caja(16, 3, z + 7, 57, 27, .7, g_); [o.arco(0, 0, 0, 2.6, 5.4, 4, .6, c, 0, cx=-10 + k * 4, cy=-13.2) for k in range(14)] if False else None
    for k in range(14): X = -10 + k * 4; o.arco(X, -13.4, z, 2.5, 5.6, 4, .8, c); o.caja(X, -12.0, z, 3.8, .2, 5.4, osc)
    o.caja(18, -13.2, z + 5.6, 56, 1.2, .8, g_); o.caja(6, 4, z + 7.7, 16, 14, 6.4, c); o.caja(6, 4, z + 14.1, 17, 15, .6, g_); o.cil(6, 4, z + 14.7, 5.6, 6.4, c, n=36); o.cil(6, 4, z + 21.1, 6.1, .6, g_, n=36); [o.caja(6 + 5.9 * math.cos(a), 4 + 5.9 * math.sin(a), z + 21.7, .7, .5, 1.1, c, g=a + pi / 2) for a in np.linspace(0, 2 * pi, 19)[:-1]]
    for k in range(8): a = k * pi / 4; o.caja(6 + 5.62 * math.cos(a), 4 + 5.62 * math.sin(a), z + 16, 1.2, .2, 2.8, osc, g=a + pi / 2)
    o.caja(-30, 2, z, 30, 26, 7.4, c); o.caja(-30, 2, z + 7.4, 31, 27, .6, g_); o.caja(-30, 5, z + 8, 22, 17, 5.6, c); o.caja(-30, 5, z + 13.6, 23, 18, .7, g_)
    for k in range(8): X = -44 + k * 4; o.arco(X, -11.2, z, 2.5, 6, 4, .6, c); o.caja(X, -10.7, z, 3.8, .2, 5.8, osc)
    for k in range(10): o.cil(-41 + k * 2.45, -5.2, z + 8, .28, 4.4, c, n=12); o.caja(-41 + k * 2.45, -10.8, z + 8, .4, .3, 1.0, c)
    o.caja(-30, -5.2, z + 12.4, 23, 1, .8, c); o.caja(-30, -3.6, z + 8, 22, .2, 4.2, osc)
    o.tubo((6, 4, z + 21), (6, 4, z + 31), .12, metal("#8A8A8A"), n=8); o.malla([(6, 4, z + 30.8), (8, 3.7, z + 30.9), (10, 4.2, z + 30.6), (12, 3.8, z + 30.8), (12, 3.8, z + 28.2), (10, 4.2, z + 28), (8, 3.7, z + 28.3), (6, 4, z + 28.2)], [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], liso("#D9D2C0"))
    for k in range(26): u = k / 25; a = -2.2 + u * 3.4; R = 118 - u * 58; x, y = R * 1.15 * math.cos(a), R * math.sin(a); o.caja(x, y, float(f(np.float64(x), np.float64(y))) - .6, 15, 7, 1.4, estuco("#B9A680", None, .6, .5), g=a + pi / 2)
    o.cierra(); fz = lambda x, y: f(np.float64(x), np.float64(y))
    bosque(1500, lambda q: (lambda x, y: (x, y) if np.hypot(x / 1.35, y) > 62 else None)(q.uniform(-420, 420), q.uniform(-330, 420)), ("fronda", "fronda", "cipres"), fz, (1.7, 3.2), 4); bosque(150, lambda q: (lambda x, y: (x, y) if 40 < np.hypot(x / 1.35, y) < 66 and not (abs(x) < 50 and abs(y) < 25) else None)(q.uniform(-90, 90), q.uniform(-66, 66)), ("fronda", "cipres"), fz, (.8, 1.5), 5)
    gente(40, rect(-44, 44, -21, -14.5), OSC, 5, z=lambda x, y: z + .8, ropas=("traje", "falda"), piel="#B98A68")
    graba("chapultepec", [(-112, -118, 47), (-84, -128, 52), (-48, -134, 59)], [(-4, 0, 44), (-3, 0, 46), (-2, 0, 48)], [44, 43, 42], 4)


def locomotora(o, x0=0, z0=0):
    """locomotora de vapor tipo 4-6-0 con ténder; avanza hacia +X"""
    n = liso("#16171A", .38, .55, .1); r_ = liso("#6E1F1C", .5, .2); la = metal("#C79A45", .28); ma = madera("#7A4A26", "#3E2412"); ac = metal("#8E9094", .35); vi = vidrio("#2B3A44")
    o.caja(x0, 0, z0 + 1.05, 11.4, 1.5, .28, n)
    cy = lambda a, b, r, m, k=28: o.tubo((x0 + a, 0, z0 + 2.45), (x0 + b, 0, z0 + 2.45), r, m, n=k)
    cy(-1.4, 4.6, .82, n); cy(4.6, 5.5, .86, n); cy(5.5, 5.62, .7, la); cy(5.62, 5.72, .3, n)
    for a in (-1.2, .2, 1.8, 3.2, 4.55): cy(a, a + .07, .84, la)
    o.giro(x0 + 5.0, 0, z0 + 3.2, [(.24, 0), (.2, .5), (.24, .95), (.5, 1.35), (.46, 1.5), (.3, 1.52)], n, 26); o.giro(x0 + 3.0, 0, z0 + 3.15, [(.42, 0), (.42, .4), (.3, .66), (.05, .78)], la, 24); o.giro(x0 + .6, 0, z0 + 3.15, [(.4, 0), (.4, .42), (.28, .66), (.05, .76)], la, 24); o.giro(x0 + 1.9, 0, z0 + 3.2, [(.05, 0), (.2, .12), (.22, .36), (.05, .44)], la, 18)
    o.caja(x0 + 5.75, 0, z0 + 3.35, .5, .5, .62, n); o.tubo((x0 + 6.0, 0, z0 + 3.66), (x0 + 6.06, 0, z0 + 3.66), .2, luz("#FFE2A0", 10), n=20)
    o.caja(x0 - 2.6, 0, z0 + 1.3, 2.2, 2.5, 2.4, r_); [o.caja(x0 - 2.5 + q * .55, s * 1.26, z0 + 2.45, .7, .04, .9, vi) for q in (-1, 1) for s in (-1, 1)]; o.dos_aguas(x0 - 2.6, 0, z0 + 3.7, 2.5, 2.7, .42, n, 0, .22)
    # defensa (trompa)
    for k in range(9): y = -1.1 + k * .275; o.tubo((x0 + 6.0, y * .9, z0 + 1.05), (x0 + 7.0 - abs(y) * .5, y, z0 + .16), .035, r_, n=5)
    o.caja(x0 + 5.95, 0, z0 + 1.0, .3, 2.5, .3, r_); o.tubo((x0 + 6.95, 0, z0 + .16), (x0 + 6.4, 1.15, z0 + .16), .045, r_, n=5); o.tubo((x0 + 6.95, 0, z0 + .16), (x0 + 6.4, -1.15, z0 + .16), .045, r_, n=5)
    def rueda(x, r, s, rad=12):
        y = s * .8; k = 32
        for i in range(k): a, b = 2 * pi * i / k, 2 * pi * (i + 1) / k; o.tubo((x + r * math.cos(a), y, z0 + r + .04 + r * math.sin(a)), (x + r * math.cos(b), y, z0 + r + .04 + r * math.sin(b)), .055, ac, n=6); o.tubo((x + r * .92 * math.cos(a), y, z0 + r + .04 + r * .92 * math.sin(a)), (x + r * .92 * math.cos(b), y, z0 + r + .04 + r * .92 * math.sin(b)), .05, r_, n=5)
        for i in range(rad): a = 2 * pi * i / rad; o.tubo((x, y, z0 + r + .04), (x + r * .93 * math.cos(a), y, z0 + r + .04 + r * .93 * math.sin(a)), .03, r_, n=5)
        o.tubo((x, y - .08, z0 + r + .04), (x, y + .08, z0 + r + .04), .13, n, n=12)
    for s in (-1, 1):
        for x in (-1.5, .35, 2.2): rueda(x0 + x, .82, s)
        for x in (3.9, 5.0): rueda(x0 + x, .42, s, 8)
        o.tubo((x0 - 1.5, s * .98, z0 + .62), (x0 + 2.2, s * .98, z0 + .62), .06, ac, n=8); o.tubo((x0 + .35, s * 1.06, z0 + .62), (x0 + 3.6, s * 1.06, z0 + 1.0), .05, ac, n=8); o.tubo((x0 + 3.5, s * 1.0, z0 + 1.02), (x0 + 5.0, s * 1.0, z0 + 1.02), .3, n, n=20); o.tubo((x0 + 5.0, s * 1.0, z0 + 1.02), (x0 + 5.06, s * 1.0, z0 + 1.02), .24, la, n=20); o.caja(x0 + 1.0, s * 1.12, z0 + 1.55, 6.4, .5, .07, n); o.tubo((x0 - 1.4, s * .92, z0 + 3.0), (x0 + 4.8, s * .92, z0 + 3.0), .025, la, n=5)
    # ténder
    X = x0 - 7.2; o.caja(X, 0, z0 + 1.05, 6, 2.3, .22, n); o.caja(X, 0, z0 + 1.27, 5.8, 2.4, 1.5, r_); o.caja(X, 0, z0 + 2.7, 6, 2.56, .1, la); o.tronco(X + .4, 0, z0 + 2.8, 4, 2.0, .5, liso("#17120E", .9), 2.6, 1.0)
    for x in (-2.1, -1.0, 1.0, 2.1): [rueda(X + x, .42, s, 8) for s in (-1, 1)]
    return X - 3.4


def vagon(o, x, z0, c="#6E2A1E", L=13):
    n = liso("#16171A", .5, .3); m = liso(c, .55, var=.2); t = liso("#3A3632", .8); vi = vidrio(); cr = liso("#D9C08A", .6)
    o.caja(x, 0, z0 + 1.0, L, 2.5, .25, n); o.caja(x, 0, z0 + 1.25, L - 1.6, 2.6, 2.1, m); o.caja(x, 0, z0 + 1.95, L - 1.6, 2.64, .06, cr); o.caja(x, 0, z0 + 3.35, L - .4, 2.9, .14, t); o.caja(x, 0, z0 + 3.5, L - .6, 1.6, .4, m); o.caja(x, 0, z0 + 3.9, L - .4, 1.8, .1, t)
    for k in range(10): [o.caja(x - (L - 1.6) / 2 + .9 + k * (L - 3.2) / 9, s * 1.31, z0 + 2.15, .72, .05, .85, vi) for s in (-1, 1)]
    for q in (-1, 1):
        for d in (-.8, .8):
            for s in (-1, 1): X = x + q * (L / 2 - 2.4) + d; [o.tubo((X + .42 * math.cos(a), s * .8, z0 + .46 + .42 * math.sin(a)), (X + .42 * math.cos(a + .4), s * .8, z0 + .46 + .42 * math.sin(a + .4)), .06, n, n=6) for a in np.arange(0, 6.3, .4)]; o.tubo((X, s * .74, z0 + .46), (X, s * .86, z0 + .46), .36, n, n=16)
        o.tubo((x + q * L / 2, 0, z0 + .95), (x + q * (L / 2 + .5), 0, z0 + .95), .08, n, n=6)


def via(o, x0, x1, z, balasto=True):
    ma = madera("#4E3A28", "#2A1E14"); ac = metal("#8E8A86", .4)
    for k in range(int((x1 - x0) / .7)): o.caja(x0 + k * .7, 0, z - .16, .24, 2.6, .16, ma)
    for s in (-.76, .76): o.caja((x0 + x1) / 2, s, z, x1 - x0, .07, .1, ac)
    if balasto: o.tronco((x0 + x1) / 2, 0, z - .75, x1 - x0, 6.4, .66, roca("#7E766A", "#4E483F", 6), x1 - x0, 3.6)


def tren(suj=False):
    """tren de vapor sobre un viaducto de hierro en la sierra. Se rinde el paisaje y, aparte, el convoy"""
    limpia(); cielo(36, 222, nubes=.8, cenit="#4478A0", horizonte="#DDE2D6", sol=6.2, fuerza=.3); r = random.Random(47); zv = 30.0; hie = metal("#5E4A40", .6)
    V = -30.0  # metros que avanza la cámara respecto del convoy durante la toma (convoy hacia +X)
    ojo, mira = [(34, -52, 40), (36, -50, 39), (36, -47, 38)], [(4, 0, 27), (6, 0, 28), (8, 0, 29)]; ojo2, mira2 = [(21, -11, 33.2), (20, -11.5, 33.6), (18.5, -12, 34.2)], [(5, 0, 32.2), (5, 0, 32.4), (4, 0, 32.7)]
    if suj:
        o = Obra(); x = locomotora(o, 0, zv)
        for k in range(5): vagon(o, x - 6.8 - k * 14, zv, "#6E2A1E" if k else "#3E4A3C")
        o.cierra(); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .75
        d = [(16, 0, 0), (0, 0, 0), (-16, 0, 0)]; graba("tren_convoy", [tuple(np.add(a, b)) for a, b in zip(ojo, d)], [tuple(np.add(a, b)) for a, b in zip(mira, d)], [44, 44, 44], 4)
        d = [(5, 0, 0), (0, 0, 0), (-5, 0, 0)]; graba("loco_convoy", [tuple(np.add(a, b)) for a, b in zip(ojo2, d)], [tuple(np.add(a, b)) for a, b in zip(mira2, d)], [46, 46, 46], 5, spp=18); return
    def f(X, Y): b = zv * np.clip((np.abs(X + 8) - 38) / 42, 0, 1) ** .8; q = np.clip((np.hypot(X, Y - 40) - 130) / 500, 0, 1); return np.where(np.abs(Y) < 5, b, b * (1 + .3 * ruido2(X / 40, Y / 40, 4)) + np.clip((np.abs(Y) - 10) / 90, 0, 1) * 34 * (ruido2(X / 60 + 4, Y / 60, 5) - .35) * np.clip((np.abs(X + 8) - 20) / 60, 0, 1)) + q * 560 * np.maximum(ruido2(X / 420 + 6, Y / 420 + 2, 6) - .16, 0) - .8 * (np.abs(Y) < 6)
    rejilla(3400, 620, f, suelo("#5E6A34", "#3E5526", "#7A7444", .8)); o = Obra(); via(o, -260, 260, zv, False); o.caja(-8, 0, zv - 1.6, 110, 3.6, 1.4, hie)
    for s in (-1.7, 1.7):
        for k in range(56): o.tubo((-62 + k * 2, s, zv - 1.6), (-61 + k * 2, s, zv - .2), .06, hie, n=5); o.tubo((-61 + k * 2, s, zv - .2), (-60 + k * 2, s, zv - 1.6), .06, hie, n=5); o.tubo((-62 + k * 2, s * 1.05, zv), (-62 + k * 2, s * 1.05, zv + 1.0), .03, hie, n=4)
        o.tubo((-62, s * 1.05, zv + 1), (48, s * 1.05, zv + 1), .03, hie, n=5)
    for k in range(8):
        x = -52 + k * 12.6; zb = float(f(np.float64(x), np.float64(8))) - 1; zb = min(zb, zv - 3)
        for sx in (-1, 1):
            for sy in (-1, 1):
                o.tubo((x + sx * 1.0, sy * 1.6, zv - 1.6), (x + sx * 2.0, sy * 4.6, zb), .17, hie, n=8)
        nn = max(1, int((zv - 1.6 - zb) / 4.5))
        for j in range(nn):
            def Q(sx, sy, t): return (x + sx * (1 + t), sy * (1.6 + 3 * t), zv - 1.6 + (zb - zv + 1.6) * t)
            a, b = j / nn, (j + 1) / nn
            for sy in (-1, 1): o.tubo(Q(-1, sy, a), Q(1, sy, b), .05, hie, n=4); o.tubo(Q(1, sy, a), Q(-1, sy, b), .05, hie, n=4); o.tubo(Q(-1, sy, b), Q(1, sy, b), .07, hie, n=4)
            for sx in (-1, 1): o.tubo(Q(sx, -1, a), Q(sx, 1, b), .05, hie, n=4); o.tubo(Q(sx, 1, a), Q(sx, -1, b), .05, hie, n=4); o.tubo(Q(sx, -1, b), Q(sx, 1, b), .07, hie, n=4)
        o.caja(x, 0, zb - 1.5, 6.4, 12, 2, piedra("#9A8C78"))
    o.cierra(); fz = lambda x, y: f(np.float64(x), np.float64(y))
    bosque(3600, lambda q: (lambda x, y: (x, y) if abs(y) > 8.5 and not (y < 0 and -75 < x - 34 < 40 and y > -70 and fz(x, y) > 17) else None)(q.uniform(-330, 330), q.uniform(-110, 420)), ("fronda", "fronda", "palma", "cipres"), fz, (1.0, 2.1), 4)
    graba("tren_fondo", ojo, mira, [44, 44, 44], 4); graba("loco_fondo", ojo2, mira2, [46, 46, 46], 4)


def tren_convoy(): tren(True)


def escuela():
    """escuela rural de los años veinte, con clase al aire libre"""
    limpia(); cielo(38, 226, nubes=.65, cenit="#4A80AE", horizonte="#E6DFCC", sol=4.5); r = random.Random(48); f = cerros(170, 210, 260, 10); rejilla(2600, 380, f, suelo("#8F7D50", "#6E7038", "#AA9762", 1)); o = Obra(); ad = estuco("#C08A62", "#8E6040", .6, .8); cal = estuco("#E8E0CC", "#B5A88A", .5, .8); te = estuco("#A9583A", "#7A3E28", .5, 1.2); ma = madera("#6A4526", "#3A2413"); osc = liso("#1C1410"); ve = liso("#2B4A3A", .8)
    o.caja(0, 7, 0, 15, 7, 4.0, cal); o.caja(0, 7, 0, 15.1, 7.1, .9, estuco("#8E3F30", None, .5, 1)); o.dos_aguas(0, 6.4, 4, 15, 9.6, 2.2, te)
    for k in range(6): o.caja(-7 + k * 2.8, 1.9, 0, .28, .28, 3.9, ma)
    o.caja(0, 1.9, 3.8, 15.4, .3, .3, ma); o.caja(0, 3.4, 4.25 - .1, 15.6, .1, .1, ma)
    for x, w, h, z in ((0, 1.4, 2.6, 0), (-4.4, 1.7, 1.5, 1.2), (4.4, 1.7, 1.5, 1.2)): o.caja(x, 3.46, z, w, .12, h, osc); o.caja(x, 3.42, z + h, w + .4, .16, .16, ma)
    o.caja(-2.3, 1.0, .75, 2.6, .07, 1.5, ve); [o.tubo((-2.3 + s * 1.2, .9, 0), (-2.3 + s * 1.05, 1.08, 2.4), .05, ma, n=6) for s in (-1, 1)]; o.caja(-2.3, .95, .7, 2.8, .12, .07, ma); o.caja(-2.3, .95, 2.22, 2.8, .1, .07, ma)
    fu = FU / "cormorant-garamond-latin-600-normal.ttf"; ti = liso("#E6E2D4", .9)
    for k, t in enumerate(("a  e  i  o  u", "tierra", "libro")): texto(t, -2.3, .955, 1.86 - k * .42, .34, ti, 0, pi / 2, .002, fu if fu.exists() else None)
    for f_ in range(4):
        for k in range(6): x, y = -5.6 + k * 1.35, -1.4 - f_ * 1.25; o.caja(x, y, 0, 1.1, .3, .4, ma); pon(figura(r.choice(CLARO + ["#B5563A", "#6E8A9A", "#C89A4A"]), "sienta", None, "#8C5A3C", None, r.randrange(5), False, "tunica"), x + r.uniform(-.1, .1), y, .36, .74, pi + r.uniform(-.25, .25))
    pon(figura("#6E7A8A", "pie", None, "#A9744F", "#2E3440", 2, False, "falda"), -.3, .7, 0, 1, .4)
    o.tubo((7.6, -1.6, 0), (7.6, -1.6, 7.4), .055, ma, n=8)
    for q, c in enumerate(("#1F6B45", "#EDE6D6", "#9E2B25")):
        vs = []; 
        for i in range(5):
            for z in (5.9, 7.2): t = (q + i / 4) * .72; vs.append((7.6 + t, -1.6 + .16 * math.sin(t * 3.4), z - .05 * t))
        o.malla(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(4)], liso(c, .85), True)
    for k in range(9): a = r.random() * 6.3; choza(o, 34 * math.cos(a) * r.uniform(1, 2), 26 + 30 * abs(math.sin(a)), r.random() * 3, 6, 4.2)
    for k in range(26): o.tubo((-14 + k * 1.1, -9.8 + .3 * math.sin(k), 0), (-14 + k * 1.1, -9.8 + .3 * math.sin(k), 1.1), .05, ma, n=5) if False else None
    o.cierra()
    for i in range(22):
        for j in range(8): pon(arbol("maiz", r.randrange(5)), 12 + i * 1.0, 4 + j * 1.4, 0, 1.0, r.random() * 6)
    gente(8, rect(3.5, 7, -5, 0), CLARO + ["#46382C"], 5, sombrero=.8, ropas=("traje", "falda"), piel="#8C5A3C", mira=(-2, 1)); bosque(150, anillo(24, 160, 0, 40), ("fronda", "nopal", "maguey", "organo"), f, (.9, 1.7), 4); pon(arbol("fronda", 2), -9.4, 1.4, 0, 1.5, 1); pon(arbol("fronda", 3), 11, -1, 0, 1.2, 2)
    graba("escuela", [(7.5, -14, 6), (5, -14.2, 5), (2, -13.6, 4.2)], [(-1, 2, 1.7), (-1, 2, 1.9), (-1, 2, 2.1)], [50, 49, 48], 4)


def hacienda():
    """casco de hacienda y jacales de peones; escena tipo del cambio de siglo"""
    limpia(); cielo(18, 250, nubes=.7, cenit="#4C7496", horizonte="#EFCF9C", sol=4.6, color_sol="#FFD19A"); r = random.Random(49); f = cerros(420, 330, 460, 13); rejilla(5000, 380, f, suelo("#93794C", "#7A7038", "#B0966A", .8)); o = Obra(); c = estuco("#D9A878", "#9E7248", .55, .5); bl = estuco("#E6DCC4", None, .5, .6); osc = liso("#1C1410"); te = estuco("#A9583A", "#7A3E28", .5, .8); pi_ = estuco("#B7A78C", None, .5, .7); ad = estuco("#9C7650", "#6E5034", .7, 1); ma = madera()
    o.caja(0, 60, 0, 64, 26, 10, c); o.caja(0, 60, 10, 65, 27, .7, pi_)
    for k in range(13): X = -28.8 + k * 4.8; o.arco(X, 46.6, 0, 3.2, 4.6, 4.8, .8, bl); o.arco(X, 46.6, 5, 3.0, 4.4, 4.8, .7, bl); o.caja(X, 47.4, 0, 4.4, .2, 4.4, osc); o.caja(X, 47.4, 5, 4.4, .2, 4.2, osc); o.caja(X, 46.2, 5, 4.7, .1, 1.0, liso("#2A2420", .5))
    o.caja(0, 46.6, 4.6, 63, 1.2, .4, pi_); o.caja(0, 46.6, 9.4, 63, 1.2, .5, pi_); o.caja(46, 62, 0, 12, 30, 11, bl); torre(o, 41, 45, 0, 5.4, 13, bl, pi_, 1, 6); o.caja(48, 46.8, 0, 3, .4, 5, osc); cupula(o, 46, 68, 11, 4.6, estuco("#C99A45", None, .5, .6), pi_)
    o.caja(-52, 66, 0, 22, 34, 8, ad); o.dos_aguas(-52, 66, 8, 22, 34, 3.4, te, 0) if False else o.tronco(-52, 66, 8, 23, 35, 3, te, 2, 30); o.cil(-60, 48, 0, 1.7, 27, piedra("#A9684A", "#8E5238", "#6A3E2C", .5, .2, .02), 1.05, 20); o.cil(-60, 48, 27, 1.5, .8, pi_, n=20)
    for x0, y0, x1, y1 in ((-74, 36, -10, 36), (10, 36, 70, 36)): o.caja((x0 + x1) / 2, y0, 0, x1 - x0, .8, 3, bl)
    o.arco(0, 36, 0, 6, 8, 12, 1.4, bl); 
    for x, y, g in ((-16, -8, .3), (-25, 0, -.2), (-13, 5, .1), (-32, -10, .5), (-22, 11, 0), (15, 6, -.3), (24, -3, .2), (31, 9, -.1), (20, 14, .4)): o.caja(x, y, 0, 5.6, 4, 2.2, ad, g=g); o.techo(x, y, 2.2, 5.6, 4, 2.3, paja("#8E7A50", "#4E4028"), g); o.caja(x + math.sin(g) * 2, y - math.cos(g) * 2.02, 0, .9, .1, 1.7, osc, g=g)
    for k in range(5): carreta(o, r.uniform(-8, 9), r.uniform(8, 32), r.uniform(1.2, 1.9))
    o.cierra()
    for i in range(-26, 27):
        for j in range(16):
            x, y = i * 3.1, -44 + j * 2.5
            if abs(x) > 5 and y < -14: pon(arbol("maguey", (i + j) % 5), x + r.uniform(-.2, .2), y, 0, r.uniform(.8, 1.15), r.random() * 6)
    gente(34, rect(-46, 46, -44, -15), CLARO, 6, sombrero=.85, ropas=("traje",), piel="#8C5A3C", poses=("carga", "anda", "pie")); gente(44, rect(-34, 34, -12, 30, ((-16, -8, 7, 6), (15, 6, 7, 6), (24, -3, 7, 6), (-13, 5, 7, 6), (-25, 0, 7, 6))), CLARO + ["#6E5A45"], 7, sombrero=.6, ropas=("traje", "falda"), piel="#8C5A3C"); gente(7, rect(-20, 20, 40, 45), OSC, 9, ropas=("traje", "falda"), piel="#C69A78"); bosque(240, anillo(90, 480), ("fronda", "nopal", "seco", "organo"), f, (1, 2), 4)
    graba("hacienda", [(-26, -62, 21), (-17, -60, 17), (-7, -56, 13.5)], [(0, 30, 3), (0, 32, 4), (0, 34, 5)], [46, 45, 44], 4); graba("jacales", [(-36, -24, 5.2), (-32, -25, 4.8), (-27, -25, 4.6)], [(-17, 6, 2.4), (-15, 8, 2.6), (-12, 10, 3)], [46, 45, 44], 4)


def petroleo():
    """campo petrolero de la costa del Golfo, primeras décadas del siglo XX"""
    limpia(); cielo(12, 272, nubes=.8, cenit="#42647E", horizonte="#EDBE88", sol=4.2, color_sol="#FFC284", fuerza=.14); r = random.Random(50); f = cerros(600, 60, 520, 14); rejilla(6000, 340, f, suelo("#6E5C3C", "#55602E", "#857048", .8)); o = Obra(); ma = madera("#6A4A2C", "#33210F"); ch = metal("#7E7268", .6); chi = metal("#8E4A34", .7); osc = liso("#17130F", .4); e = estuco("#B9A07A", None, .6, .8)
    def torre_p(x, y, h=25, b=3.4):
        t = .55; n = 7
        P = lambda sx, sy, u: (x + sx * (b + (t - b) * u), y + sy * (b + (t - b) * u), h * u)
        for sx in (-1, 1):
            for sy in (-1, 1): o.tubo(P(sx, sy, 0), P(sx, sy, 1), .16, ma, n=6)
        for k in range(n):
            a, c = k / n, (k + 1) / n
            for (p, q) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): o.tubo(P(*p, a), P(*q, c), .07, ma, n=5); o.tubo(P(*q, a), P(*p, c), .07, ma, n=5); o.tubo(P(*p, c), P(*q, c), .09, ma, n=5)
        o.caja(x, y, h, 2.0, 2.0, .2, ma); o.tubo((x, y, 0), (x, y, h), .05, ch, n=6); o.caja(x, y, 0, b * 2 + .6, b * 2 + .6, .3, ma); o.caja(x + 7, y, 0, 6, 4.4, 2.8, ma); o.dos_aguas(x + 7, y, 2.8, 6, 4.4, 1.2, ch)
        o.tubo((x + 1, y, 3.4), (x + 6, y, 2.4), .16, ma, n=6); o.tubo((x + 3.2, y, 0), (x + 3.2, y, 3), .14, ma, n=6)
    pos = [(-13, 14), (12, 24), (-30, 40), (30, 52), (-6, 62), (52, 84), (-52, 78), (12, 104), (-28, 118), (44, 134), (-74, 136), (84, 120), (0, 160)]
    for x, y in pos: torre_p(x, y, r.uniform(22, 27))
    for x, y, q, h in ((-34, 4, 7.5, 7), (-52, 14, 7.5, 7), (38, 12, 8.5, 8), (60, 22, 8.5, 8), (78, 44, 8.5, 8), (-80, 40, 7, 6)): o.cil(x, y, 0, q, h, chi, n=48); o.giro(x, y, h, [(q + .1, 0), (.1, 1.3)], ch, 48); [o.cil(x, y, k * h / 4, q + .04, .1, ch, n=48) for k in range(5)]; [o.caja(x + q * math.cos(-1.9) * 1.02, y + q * math.sin(-1.9) * 1.02, k * .4, .5, .1, .05, ch) for k in range(int(h / .4))]
    for y, z in ((3.0, .5), (3.6, .5), (4.2, .5)): o.tubo((-140, y - 6, z), (140, y - 6, z), .17, ch, n=8); [o.caja(x, y - 6, 0, .3, .5, .4, ma) for x in range(-138, 140, 6)] if y == 3.6 else None
    for x, y, a, b in ((-8, 0, 9, 5), (22, 2, 12, 6)): o.caja(x, y + 4, 0, a, b, 3.4, e); o.dos_aguas(x, y + 4, 3.4, a, b, 1.8, chi)
    o.cil(26, 4, 3.4, .5, 9, chi, .42, 14); o.cil(-10, 5, 3.4, .45, 8, chi, .4, 14); o.caja(4, -16, 0, 200, 6, .1, estuco("#7E6A48", "#54452E", .7, .5)); o.tronco(-22, -7, 0, 12, 8, .25, osc)
    o.cierra(); gente(38, rect(-34, 34, -19, 1), ["#D9CDB4", "#6E6450", "#46382C", "#8E8470", "#3A4654"], 6, sombrero=.8, ropas=("traje",), piel="#8C5A3C"); bosque(700, lambda q: (lambda x, y: (x, y) if abs(x) > 100 or y > 175 or y < -34 else None)(q.uniform(-520, 520), q.uniform(-60, 700)), ("palma", "fronda", "fronda"), f, (1.2, 2.4), 4)
    graba("petroleo", [(-24, -44, 11), (-14, -44, 9), (-3, -41, 7.5)], [(0, 24, 9), (0, 26, 9.5), (0, 28, 10.4)], [46, 45, 44], 4)


def ciudad():
    """transformación de una ciudad del altiplano en tres momentos: años treinta, sesenta y noventa"""
    limpia(); cielo(28, 236, nubes=.65, cenit="#4F7E9E", horizonte="#E4D9C2", sol=4.5, color_sol="#FFE6C4"); r = random.Random(51); rejilla(34000, 420, lambda X, Y: np.where(np.hypot(X, Y) < 4600, 0, sierra_cuenca(X, Y)) - .2, nieve()); com, ca, cb, cc = [coleccion(q) for q in ("comun", "c1930", "c1960", "c1990")]; as_ = estuco("#5A5650", "#3E3B37", .6, .15, .9); ban = estuco("#A39A8A", "#7E766A", .6, .3); ver = suelo("#5E6A34", "#48592A", "#7A7444", 2); con = estuco("#C9C0AE", "#9A9080", .45, .3); osc = liso("#1C1A1A")
    o = Obra(com); o.caja(0, 700, -.1, 5200, 5200, .1, as_); PX, PY = 82, 104
    for i in range(-16, 17):
        for j in range(-5, 26): o.caja(i * PX, j * PY, 0, PX - 18, PY - 18, .25, ver if (i in (-2, -1) and j in (2, 3)) else ban)
    # Bellas Artes, presente en los tres momentos
    bx, by = -PX * .0, PY * 2; m = estuco("#E6DFD0", "#BDB29A", .35, .4); o.caja(bx, by, .2, 58, 74, 3, m); o.caja(bx, by, 3.2, 52, 66, 18, m); o.caja(bx, by + 4, 21, 30, 36, 6, m); cu = estuco("#C98A3C", "#8E5A2A", .5, .6, .5); o.esfera(bx, by + 4, 27, 13, cu, 1, 1, .8, 40, 12, z0=.5); o.cil(bx, by + 4, 37, 2, 4, m, n=16); [o.esfera(bx + sx * 13, by + 4 + sy * 15, 26, 6, cu, 1, 1, .8, 24, 8, z0=.5) for sx in (-1, 1) for sy in (-1, 1)]; o.arco(bx, by - 37.4, 3, 11, 16, 20, 1.4, m); o.caja(bx, by - 36.8, 3, 11, .4, 14, osc); [o.cil(bx + q * 4.6, by - 35.6, 3.2, .9, 12, m, n=14) for q in (-5, -4, -3, 3, 4, 5)]
    for x in range(9): o.caja(0, 0, 0, .01, .01, .01, m)
    o.cierra(); bosque(130, rect(-2 * PX - 28, -PX + 28, 2 * PY - 38, 3 * PY + 38), ("fronda",), esc=(1.5, 2.4), sem=2, col=com); bosque(260, lambda q: (q.choice(range(-6, 7)) * PX + PX / 2 + q.choice([-7, 7]), q.uniform(-160, 900)), ("fronda",), esc=(1.0, 1.6), sem=3, col=com)
    def lote(o, x, y, alt, mats, n=2, az=True):
        w, d = (PX - 22) / n, (PY - 22) / n
        for a in range(n):
            for b in range(n):
                h = alt(); X, Y = x + (a - (n - 1) / 2) * w, y + (b - (n - 1) / 2) * d; m = r.choice(mats); o.caja(X, Y, .2, w * .94, d * .94, h, m); o.caja(X, Y, .2 + h, w * .95, d * .95, .9, con)
                if az: o.caja(X + r.uniform(-w, w) * .22, Y + r.uniform(-d, d) * .22, h + 1, w * .28, d * .24, r.uniform(2, 3.6), con)
    lib = lambda i, j: (i in (-2, -1) and j in (2, 3)) or (i == 0 and j == 2)
    v30 = [ventanas(c, "#2A2622", 3.0, 4.2, 1.6, .8) for c in ("#D2C2A2", "#C49A78", "#DDD2B8", "#B07C60", "#C9B48E", "#BFA888")]; v60 = [ventanas(c, v, a, 3.4, j, .4) for c, v, a, j in (("#D8D4C8", "#2B3A44", 2.4, .7), ("#C4B8A0", "#33424A", 3.2, 1.0), ("#A9AFAE", "#24343E", 2.0, .5), ("#C98E62", "#2E3A40", 2.8, .9), ("#DAD2C0", "#3A4A50", 4.0, .8))]; v90 = [ventanas(c, v, a, 3.6, j, .2) for c, v, a, j in (("#7E8E98", "#1E3440", 2.0, .25), ("#B9B4A8", "#263A46", 3.0, .6), ("#5E7480", "#16303E", 1.8, .2), ("#C9C2B4", "#2E444E", 2.6, .5), ("#8E6A5A", "#22333C", 2.8, .5))]
    dist = lambda i, j: math.hypot(i * PX, (j - 2.5) * PY)
    oa, ob, oc = Obra(ca), Obra(cb), Obra(cc); rng = r.random
    for i in range(-16, 17):
        for j in range(-5, 26):
            if lib(i, j) or (j <= -1 and abs(i) < 4 and j < -1): continue
            x, y = i * PX, j * PY; D = dist(i, j); lejos = D > 900; s = r.random()
            mt = v30 if not lejos else [estuco(c, None, .5, .3) for c in ("#CDBE9E", "#BFA07E", "#D6CBB2")]
            alt = (lambda: r.uniform(8, 17)) if not lejos else (lambda: r.uniform(5, 10)); lote(oa, x, y, alt, mt, 2 if lejos else 3)
            if D < 1100 and D > 120 and s < .26 * math.exp(-(D / 700) ** 2) + .02:
                h = r.uniform(34, 78) if D < 700 else r.uniform(24, 48); m = r.choice(v60); ob.caja(x, y, .2, PX - 24, PY - 24, 9, v60[0]); ob.caja(x + r.uniform(-8, 8), y, 9, r.uniform(20, 28), r.uniform(48, 70), h, m); ob.caja(x, y, 9 + h, 8, 14, 5, con)
            elif not lejos: lote(ob, x, y, lambda: r.uniform(9, 27), v30[:4] + v60, 2)
            else: lote(ob, x, y, lambda: r.uniform(6, 15), [estuco(c, None, .5, .3) for c in ("#CDC6B6", "#BFB4A0", "#B9A892")], 2)
            if D < 1900 and D > 120 and s < .30 * math.exp(-(D / 900) ** 2) + .05:
                h = r.uniform(45, 105) if D < 900 else r.uniform(36, 90); m = r.choice(v90); a, b = r.uniform(26, 40), r.uniform(34, 56); oc.caja(x, y, .2, PX - 24, PY - 24, 12, v90[1]); oc.caja(x, y, 12, a, b, h, m); oc.caja(x, y, 12 + h, a * .6, b * .6, r.uniform(6, 16), r.choice(v90)); 
                if r.random() < .3: oc.tubo((x, y, 12 + h), (x, y, 12 + h + 34), .5, metal("#9A9A9A"), n=6)
            else: lote(oc, x, y, lambda: r.uniform(9, 34) if not lejos else r.uniform(7, 20), v60 + v90[1:4:2] if not lejos else [estuco(c, None, .5, .3) for c in ("#C2BDB2", "#B0A89A", "#A89A88")], 2)
    # Torre Latinoamericana (1956): 44 pisos, 182 m con antena
    tl = ventanas("#8FA3A6", "#223640", 2.2, 3.4, .5, .2)
    for q in (ob, oc): x, y = PX * 1.0 - 14, PY * 1.0 + 30; q.caja(x, y, .2, 42, 38, 36, tl); q.caja(x, y, 36, 28, 28, 98, tl); q.caja(x, y, 134, 18, 18, 12, tl); q.caja(x, y, 146, 11, 11, 8, con); q.tubo((x, y, 154), (x, y, 182), 1.0, metal("#9A9A9A"), .3, 8)
    for q in (oa, ob, oc): q.cierra()
    # tránsito
    for col, n, tonos in ((ca, 60, ["#17130F", "#2A2A2E", "#5A2420"]), (cb, 230, ["#17130F", "#7EA0A8", "#C9B48C", "#8E2F28", "#D9D2C0", "#3E5A48"]), (cc, 460, ["#D9D9D6", "#2F6B4A", "#8E2F28", "#1E1E22", "#C9C2A0", "#3E5A7A"])):
        o = Obra(col)
        for k in range(n):
            if r.random() < .55: x, y, g = (r.choice(range(-4, 5)) + .5) * PX + r.choice([-5.4, -2, 2, 5.4]), r.uniform(-190, 1000), pi / 2
            else: x, y, g = r.uniform(-420, 420), (r.choice(range(-1, 8)) + .5) * PY + r.choice([-5.4, -2, 2, 5.4]), 0
            m = liso(r.choice(tonos), .3, .2, .05); o.caja(x, y, .25, 4.3, 1.75, .75, m, g=g); o.tronco(x, y, 1.0, 2.5, 1.6, .6, vidrio(), 1.8, 1.4, g=g)
        o.cierra()
    ojo = [(-215, -300, 236), (-180, -300, 220), (-135, -290, 204)]; mira = [(20, 330, 20), (22, 330, 24), (24, 330, 30)]
    graba("ciudad", ojo, mira, [46, 46, 46], 3, {"a": ["comun", "c1930"], "b": ["comun", "c1960"], "c": ["comun", "c1990"]})
    # skyline al anochecer se obtiene con el etalonaje


def puerto():
    limpia(); cielo(26, 122, nubes=.65, cenit="#4A7DA4", horizonte="#E6DCC8", sol=4.5, color_sol="#FFE4C0"); r = random.Random(52); rejilla(14000, 2, lambda X, Y: X * 0, agua("#2A5662", .16, .4)); rejilla(9000, 260, lambda X, Y: np.clip((Y - 900) / 900, 0, 1) * 520 * np.maximum(ruido2(X / 700, Y / 700 + 3, 6) - .15, 0) - np.where(Y > 700, 0, 12), suelo("#77734A", "#55652E", "#938558", .6)); o = Obra(); con = estuco("#A9A398", "#837D72", .6, .2); cl = ["#A8402E", "#2F5F8A", "#C98A2E", "#3E7A56", "#D6D2C6", "#6E3A5A", "#1F4A5E", "#B8602E"]; cm = [liso(c, .55, .15, .2) for c in cl]; am = liso("#D9A02E", .5, .2); az = liso("#24425E", .5, .2); ro = liso("#7E2A22", .55, .2); bl = liso("#E6E2D6", .6)
    o.caja(0, 170, -6, 900, 260, 8.4, con)
    def cont(x, y, z, m, g=0.0): o.caja(x, y, z, 12.2, 2.44, 2.6, m, g=g); c, s = math.cos(g), math.sin(g); [o.caja(x + c * (-5.6 + k * .62) , y + s * (-5.6 + k * .62), z + .15, .16, 2.52, 2.3, m, g=g) for k in range(19)]
    # portacontenedores atracado
    vs = []; n = 40; L, B = 220, 31
    for i in range(n + 1):
        t = i / n; b = B / 2 * (1 - max(0, (t - .82) / .18) ** 2.2) * (1 - .25 * max(0, (.08 - t) / .08)); x = -L / 2 + L * t
        for y, z in ((-b, 13 + 3 * max(0, t - .85) / .15), (-b * .96, 2), (-b * .7, -4), (b * .7, -4), (b * .96, 2), (b, 13 + 3 * max(0, t - .85) / .15)): vs.append((x + (max(0, t - .9) * 60 if z > 8 else 0), y + 20, z))
    o.malla(vs, [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + j + 1, i * 6 + j + 1) for i in range(n) for j in range(5)], az); o.malla(vs, [(i * 6, i * 6 + 5, (i + 1) * 6 + 5, (i + 1) * 6) for i in range(n)], ro); o.caja(-80, 20, 13, 14, 28, 26, bl); [o.caja(-72.9, 20, 17 + k * 3.4, .2, 26, 1.3, liso("#1E2A30", .2)) for k in range(6)]; o.caja(-84, 20, 39, 7, 6, 7, ro); o.caja(-80, 20, 36, 5, 38, 2, bl)
    for i in range(12):
        x = -62 + i * 13.2 if i else -62; h = r.randint(3, 6)
        for j in range(11):
            for k in range(h - (r.random() < .3)): cont(x, 20 - 12.4 + j * 2.5, 13 + k * 2.65, r.choice(cm))
    for x in (-34, 22, 78):  # grúas pórtico
        for sx in (-9, 9):
            for y in (46, 70): o.caja(x + sx, y, 2.4, 1.6, 1.6, 44, am)
            o.caja(x + sx, 58, 20, 1.4, 25, 1.6, am); o.tubo((x + sx, 46, 21), (x + sx, 70, 44), .5, am, n=6)
        o.caja(x, 46, 44, 20, 1.6, 2.2, am); o.caja(x, 70, 44, 20, 1.6, 2.2, am); [o.caja(x + q, 38, 46.2, 1.2, 100, 2.4, am) for q in (-3.4, 3.4)]; [o.caja(x, -10 + k * 6, 46.4, 6, .5, .5, am) for k in range(16)]; o.tubo((x, 46, 47), (x, 46, 66), .8, am, n=8); [o.tubo((x, 46, 66), (x, y, 48.4), .22, am, n=5) for y in (-8, 12, 84)]; yy = r.uniform(4, 34); o.caja(x, yy, 43.6, 6, 5, 2.4, bl); [o.tubo((x + a, yy, 43.6), (x + a, yy, 33), .08, liso("#222222"), n=4) for a in (-4, 4)]; cont(x, yy, 30, r.choice(cm))
    for i in range(-14, 15):
        for j in range(4):
            for q in range(5):
                for k in range(r.randint(1, 5)): cont(i * 14.6, 104 + j * 34 + q * 2.7, 2.4 + k * 2.65, r.choice(cm)) if abs(i) < 10 else o.caja(i * 14.6, 104 + j * 34 + q * 2.7, 2.4 + k * 2.65, 12.2, 2.44, 2.6, r.choice(cm))
    for k in range(16): x, y = r.uniform(-120, 130), r.choice([82, 86, 92]); g = 0; o.caja(x, y, 3.4, 12.8, 2.4, .3, liso("#222222")); cont(x, y, 3.7, r.choice(cm)); o.caja(x + 8.2, y, 2.9, 2.6, 2.4, 2.9, r.choice(cm)); [o.caja(x + q, y, 2.4, 1.0, 2.5, 1.0, liso("#17130F")) for q in (-5, -3.8, 4.6, 8.2)]
    for i in range(6): o.caja(-300 + i * 90, 262, 2.4, 80, 34, 13, bl); o.dos_aguas(-300 + i * 90, 262, 15.4, 80, 34, 4, liso("#8E9AA0", .5, .3))
    o.cierra(); graba("puerto", [(150, -120, 62), (128, -128, 54), (100, -132, 46)], [(5, 40, 16), (5, 42, 18), (2, 44, 20)], [44, 43, 42], 4)


def maiz():
    """del teocintle a la mazorca: cuatro modelos a escala relativa; las formas intermedias son ilustrativas"""
    limpia(); cielo(0, 0, nubes=0, sol=0, fuerza=.01, cenit="#3A4636", horizonte="#141812"); r = random.Random(53); o = Obra(); o.caja(0, 0, -.5, 60, 60, .5, estuco("#2C2A22", "#1A1913", .5, .6, .7)); g1 = liso("#A9A468", .6, var=.4, esc=3); g2 = liso("#6E5A38", .45, var=.5, esc=4); hj = liso("#9CA05A", .7, var=.35, esc=3)
    def espiga(x, L, R, filas, cols, m, cas=True, inc=.12):
        base = Vector((x, 0, .16)); ej = Vector((inc, 0, 1)).normalized()
        o.cil(x, 0, 0, .34, .1, liso("#1E1C17", .5), n=40); o.tubo(tuple(base - Vector((0, 0, .1))), tuple(base), .05, hj, n=8)
        for i in range(filas):
            t = (i + .5) / filas; rr = R * (math.sin(pi * min(.98, .16 + t * .8)) ** .55); p = base + ej * (L * t)
            for j in range(cols): a = 2 * pi * (j + (.5 if i % 2 and cols > 2 else 0)) / cols; s = L / filas * .56; o.esfera(p.x + rr * math.cos(a), p.y + rr * math.sin(a), p.z, s, m if r.random() < .94 else liso("#5A2A22", .4), max(.8, 2 * pi * rr / cols / 2 / s * 1.03), max(.8, 2 * pi * rr / cols / 2 / s * 1.03), .98, 12, 8)
        o.tubo(tuple(base), tuple(base + ej * L * .97), R * .74, m, R * .3, 16)
        if cas:
            for k in range(5):
                a = 2 * pi * k / 5 + .4; vs = []; H = L * r.uniform(.5, .8)
                for q in range(9):
                    t = q / 8; d = R * (1.32 + .9 * t ** 2.4) + L / filas * .3; w = R * 1.15 * math.sin(pi * (.16 + .8 * t)) ; c, s = math.cos(a), math.sin(a); z = .1 + H * t - H * .25 * t ** 4
                    for e in (-1, -.4, .4, 1): vs.append((x + c * d * (1 - .16 * abs(e)) - s * w * e + inc * z, s * d * (1 - .16 * abs(e)) + c * w * e, z))
                o.malla(vs, [(q * 4 + e, q * 4 + e + 1, q * 4 + 5 + e, q * 4 + 4 + e) for q in range(8) for e in range(3)], hj, True)
    espiga(-2.55, .75, .055, 9, 2, g2, False); espiga(-1.2, 1.1, .12, 14, 5, liso("#B08A3E", .4, var=.3), True); espiga(.55, 1.75, .23, 21, 9, liso("#CFA648", .36, var=.25), True); espiga(2.75, 2.75, .40, 30, 13, liso("#E0B64E", .34, var=.2), True)
    o.cierra(); foco((-4, -5, 6), (0, 0, 1), 760, "#FFE6C0", 1.4); foco((5, -2, 4), (1, 0, 1), 220, "#CFE4D8", 1.4); foco((0, 5, 4), (0, 0, 1.4), 420, "#FFE9C8", 1.2)
    graba("maiz", [(-3.3, -2.5, .95), (-1.0, -4.0, 1.35), (1.6, -6.3, 2.1)], [(-2.15, 0, .5), (-.45, 0, .85), (1.1, 0, 1.35)], [40, 42, 44], 6, spp=20)


if __name__ == "__main__":
    for e in sys.argv[1:]: globals()[e]()
