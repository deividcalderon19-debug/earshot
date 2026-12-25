"""Reconstrucciones del Acto I. Uso: python blender/escenas_a.py <escena> [<escena> …]
Las medidas proceden de la bibliografía citada en docs/fuentes.md; colores, vegetación, casas y gente son hipotéticos."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import *

ROJO, CAL, OCRE, VERDE = "#8E3324", "#DCCFB2", "#B98540", "#3F6E5A"


def casas_patio(o, x, y, a, b, r, alt=4.2):
    """conjunto habitacional: cuartos alrededor de patios"""
    e = estuco(r.choice([CAL, CAL, "#CDB994", "#A65A41"]), gasto=.6); t = estuco("#CDBE9E", "#7F6F54", .7)
    n = 3; w, d = a / n, b / n
    o.caja(x, y, 0, a, b, .8, t)
    for i in range(n):
        for j in range(n):
            if (i, j) in ((1, 1), (r.randrange(3), r.randrange(3))): continue
            h = alt * r.uniform(.8, 1.15); o.caja(x + (i - 1) * w, y + (j - 1) * d, .8, w * .86, d * .86, h, e)
            o.caja(x + (i - 1) * w, y + (j - 1) * d, .8 + h, w * .9, d * .9, .35, estuco(ROJO)); o.caja(x + (i - 1) * w, y + (j - 1) * d, .8 + h + .3, w * .8, d * .8, .1, t)


def templo_teo(o, x, y, z, a, g, h=5):
    o.caja(x, y, z, a, a * .8, h, estuco(CAL, gasto=.3), g=g); o.caja(x, y, z + h * .72, a * 1.04, a * .84, h * .28, estuco(ROJO, gasto=.3), g=g)
    c, s = math.cos(g), math.sin(g); px, py = 0, -a * .4
    o.caja(x + c * px - s * py, y + s * px + c * py, z, a * .4, .3, h * .62, liso("#2A1510"), g=g)
    for k in range(-3, 4):
        px = k * a * .14; o.caja(x + c * px, y + s * px, z + h, a * .06, a * .06, 1.1, estuco(ROJO), g=g)


def teotihuacan():
    limpia(); cielo(34, 235, nubes=.55); o = Obra(); r = random.Random(4)
    rejilla(9000, 420, cerros(2300, 900, 1500, 2), suelo("#8B7A52", "#6E6D3C", "#A6946A", .4))
    rj, cal = estuco(ROJO, "#6A2418", .45, .3), estuco(CAL, gasto=.4, esc=.5); piso = estuco("#CFC0A0", "#94835F", .8, .15)
    o.caja(0, 60, 0, 46, 1560, .5, piso)
    # Pirámide del Sol, al oriente de la calzada
    x0 = 205; z = 0; b = 222
    o.caja(x0, 0, 0, 330, 330, 3, piso)
    z = 3
    for a1, a2, h in ((222, 186, 18), (172, 140, 13), (128, 100, 11), (90, 66, 12), (54, 40, 8)):
        o.tronco(x0, 0, z, a1, a1, h, rj, a2, a2); o.caja(x0, 0, z + h - .6, a2 + .6, a2 + .6, .7, cal); z += h
    templo_teo(o, x0, 0, z, 17, -pi / 2, 7)
    z = 3
    for a1, a2, h in ((222, 186, 18), (172, 140, 13), (128, 100, 11), (90, 66, 12), (54, 40, 8)):
        o.escalera(x0 - a2 / 2, 0, z, 17 if a1 > 90 else 12, (a1 - a2) / 2 + 1, h, cal, g=-pi / 2, alfarda=rj, wa=1.6); z += h
    for k in range(4): talud_tablero(o, x0 - 116 - 9, 0, 3 + 0 * k, 24, 46, 4, rj, cal, rj)
    # Pirámide de la Luna y su plaza
    y0 = 800; z = 0
    for a1, a2, h in ((150, 128, 13), (118, 98, 11), (90, 74, 9), (64, 50, 8)):
        o.tronco(0, y0, z, a1, a1 * .88, h, rj, a2, a2 * .88); o.caja(0, y0, z + h - .5, a2 + .5, a2 * .88 + .5, .6, cal)
        o.escalera(0, y0 - a2 * .44, z, 18 if a1 > 100 else 14, (a1 - a2) * .44 + 1, h, cal, alfarda=rj, wa=1.5); z += h
    templo_teo(o, 0, y0, z, 18, 0, 7)
    talud_tablero(o, 0, 640, .5, 26, 26, 3, rj, cal, rj); o.escalera(0, 627.6, .5, 8, 3, 3, cal, alfarda=rj)
    for q in range(5):
        w = 66 - q * 9; talud_tablero(o, 0, y0 - 78, q * 3.3, w, 34 - q * 3, 3.3, rj, cal, rj)
    o.escalera(0, y0 - 78 - 11, 0, 15, 22, 16.5, cal, alfarda=rj, wa=1.3)
    o.caja(0, 660, 0, 200, 190, .6, piso)
    for (x, y, g) in [(-88, 700, pi / 2), (-88, 640, pi / 2), (-88, 585, pi / 2), (88, 700, -pi / 2), (88, 640, -pi / 2), (88, 585, -pi / 2)]:
        for q in range(3): talud_tablero(o, x, y, q * 3.4, 40 - q * 7, 40 - q * 7, 3.4, rj, cal, rj)
        c, s = math.cos(g), math.sin(g); o.escalera(x + s * 13, y - c * 13, 0, 11, 12, 10.2, cal, g=g, alfarda=rj); templo_teo(o, x, y, 10.2, 13, g)
    # basamentos a los lados de la calzada
    for q in (-1, 1):
        y = -690
        while y < 540:
            a = r.uniform(24, 38)
            if not (q > 0 and -175 < y < 175):
                n = r.choice([1, 2, 2, 3])
                for k in range(n): talud_tablero(o, q * (26 + a / 2), y, k * 3.3, a - k * 6, a - k * 6, 3.3, rj, cal, rj)
                g = -q * pi / 2; o.escalera(q * (26 + 1 + (n - 1) * 3), y, 0, a * .3, 3 + n * 2.6, 3.3 * n, cal, g=g, alfarda=rj, wa=.9); templo_teo(o, q * (26 + a / 2 + 1), y, 3.3 * n, a * .42, g, 4.6)
            y += a + r.uniform(5, 14)
    # Ciudadela y Templo de la Serpiente Emplumada
    o.caja(240, -560, 0, 400, 400, 1, piso)
    for (x, y, a, b) in ((240, -365, 400, 32), (240, -755, 400, 32), (424, -560, 32, 360), (56, -560, 32, 400)): talud_tablero(o, x, y, 1, a, b, 6, rj, cal, rj)
    for k in range(6): talud_tablero(o, 330, -560, 1 + k * 3.2, 64 - k * 8, 64 - k * 8, 3.2, rj, estuco("#4F7F6A"), rj)
    o.cierra()
    # conjuntos habitacionales
    o = Obra()
    for i in range(-15, 16):
        for j in range(-14, 17):
            x, y = i * 74, j * 74 + 40
            if abs(x) < 85 or (30 < x < 400 and abs(y) < 190) or (20 < x < 470 and -790 < y < -330) or (abs(x) < 130 and y > 540) or r.random() < .16 + (abs(i) + abs(j)) * .012: continue
            casas_patio(o, x + r.uniform(-4, 4), y + r.uniform(-4, 4), r.uniform(50, 62), r.uniform(50, 62), r)
    o.cierra()
    bosque(900, lambda q: (lambda x, y: (x, y) if abs(x) > 1150 or abs(y) > 1250 else None)(q.uniform(-2200, 2200), q.uniform(-2000, 2300)), ("fronda", "cipres"), esc=(1.5, 3.4))
    bosque(500, lambda q: (lambda x, y: (x, y) if abs((x + 37) % 74 - 37) > 32 and abs(x) > 90 else None)(q.uniform(-1100, 1100), q.uniform(-1000, 1200)), ("fronda", "maguey", "nopal"), esc=(1, 1.9))
    gente(420, rect(-22, 22, -500, 520), sem=2)
    gente(330, rect(-66, 66, 440, 716, ((0, 640, 28, 28),)), sem=5, tocados=.08)
    graba("teo_aerea", [(-250, -900, 330), (-330, -560, 230), (-300, -260, 150)], [(120, 120, 0), (130, 160, 0), (150, 120, 10)], [46, 46, 46], claves=4)
    graba("teo_calzada", [(-15, 380, 9), (-13, 410, 12), (-10, 440, 17)], [(4, 760, 20), (4, 770, 20), (2, 790, 20)], [50, 48, 46], claves=4)


def choza(o, x, y, g=0.0, a=5.5, b=4, h=2.1, muro=None, techo=None, redonda=False):
    muro = muro or estuco("#9C7A52", "#6E5232", .7, 1.5, 1); techo = techo or paja()
    if redonda:
        o.cil(x, y, 0, a / 2, h, muro, n=18); o.giro(x, y, h - .25, [(a / 2 + .7, 0), (a / 4 + .2, a * .36), (.05, a * .62)], techo, 18)
    else:
        o.caja(x, y, 0, a, b, h, muro, g=g); o.techo(x, y, h, a, b, a * .5, techo, g)
    c, s = math.cos(g), math.sin(g); r = (a if redonda else b) / 2
    o.caja(x + s * r, y - c * r, 0, .9, .12, h * .82, liso("#1C120B"), g=g)


def fogata(x, y, o, z=0):
    for k in range(7): o.esfera(x + .55 * math.cos(k * .9), y + .55 * math.sin(k * .9), z + .08, .17, roca("#5A5048"), n=8, m=5)
    for k in range(5): o.tubo((x + .4 * math.cos(k * 1.26), y + .4 * math.sin(k * 1.26), z + .08), (x, y, z + .42), .05, madera())
    o.giro(x, y, z + .12, [(.22, 0), (.26, .18), (.1, .5), (.01, .8)], luz("#FF9A3C", 9), 9)
    foco((x, y, z + .9), None, 260, "#FF9A4A", .3, "POINT")


def origenes():
    """campamento de cazadores-recolectores que da paso a una aldea agrícola"""
    limpia(); cielo(24, 140, nubes=.6, fuerza=.17, sol=4.4, color_sol="#FFDDB0", cenit="#5C83A0", horizonte="#EBD3AC"); r = random.Random(3)
    f0 = cerros(95, 46, 120, 3); f = lambda X, Y: f0(X, Y) + .35 * ruido2(X / 9 + 4, Y / 9 + 9, 3) * np.clip((np.hypot(X, Y) - 9) / 30, 0, 1)
    rejilla(700, 380, f, suelo("#8F7B4C", "#7A7440", "#B09A64", 2))
    bosque(110, anillo(45, 200), ("fronda", "seco", "nopal", "organo"), f, (.9, 1.8), 2)
    bosque(46, anillo(24, 70, evita=((0, -30, 40, 70),)), ("maguey", "nopal", "seco"), f, (.6, 1.1), 7)
    o = Obra()
    for k in range(26):
        a, d = r.random() * 6.3, r.uniform(20, 80); s = r.uniform(.4, 1.8); o.esfera(d * math.cos(a), d * math.sin(a), s * .15, s, roca("#7C6E5E"), r.uniform(.8, 1.5), 1, .7, 12, 8)
    o.cierra()
    ca, cb = coleccion("campamento"), coleccion("aldea")
    o = Obra(ca)
    for x, y in ((-7, 6), (6.5, 8), (1, 13)):  # paravientos de ramas y piel
        for k in range(11): a = pi * (k / 10) * 1.1 + .1; o.tubo((x + 2.2 * math.cos(a), y + 1.7 * math.sin(a), 0), (x + .5 * math.cos(a), y + .4 * math.sin(a), 2.3), .05, madera())
        o.giro(x, y, .05, [(2.25, 0), (1.5, 1.1), (.55, 2.2)], estuco("#8C6A45", "#4F3823", .8, 2), 14, ang=pi * 1.15, g0=0)
    fogata(0, 0, o)
    for k in range(5): o.tubo((2.6 + k * .28, -1.5, 0), (2.9 + k * .22, -1.2, 1.9), .025, madera()); 
    o.tubo((2.5, -1.4, 1.75), (4.1, -1.2, 1.75), .035, madera())
    o.cierra()
    for x, y, t, po, g in ((-1.9, .7, "#7A5634", "sienta", 1.9), (1.6, 1.1, "#8C6A45", "sienta", -2.1), (.3, 2.1, "#6A4A2E", "sienta", .1), (-1.1, -1.7, "#8C6A45", "sienta", 2.7), (4.3, -.4, "#7A5634", "pie", -1.6), (-4.6, 2.5, "#6A4A2E", "anda", 1.2), (-9.5, -1, "#8C6A45", "carga", 1.7), (-11, .8, "#7A5634", "anda", 1.7)): pon(figura(t, po, falda=None, sem=int(x * 3) % 5), x, y, 0, 1, g, ca)
    o = Obra(cb)
    for x, y, g, rd in ((-9, 7, .3, 0), (8, 9, -.3, 1), (0, 15, 0, 0), (-17, 18, .5, 1), (15, 21, -.5, 0), (-4, 27, .1, 0), (8, 31, 0, 1), (-24, 30, .4, 0), (25, 34, -.4, 1), (-13, 40, .2, 0), (5, 45, 0, 0)): choza(o, x, y, g, r.uniform(5, 6.4), 4.2, redonda=bool(rd))
    fogata(-1, 1.5, o)
    for k in range(9): o.giro(3.2 + r.uniform(-1.4, 1.4), 2.5 + r.uniform(-1.3, 1.3), 0, [(.1, 0), (.27, .16), (.3, .32), (.16, .48), (.2, .56)], liso(r.choice(["#A6562F", "#8C4526", "#C08A55"]), .8), 14)
    o.cierra()
    for i in range(15):
        for j in range(9): pon(arbol("maiz", r.randrange(5)), -20 + i * .9 + r.uniform(-.1, .1), -13 + j * 1.5, 0, r.uniform(.85, 1.15), r.random() * 6, cb)
    for i in range(11):
        for j in range(9): pon(arbol("maiz", r.randrange(5)), 9 + i * .95, -10 + j * 1.5, 0, r.uniform(.85, 1.15), r.random() * 6, cb)
    gente(22, anillo(3, 20, evita=((-13, -7, 15, 14), (14, -4, 12, 16))), ["#D9C9A6", "#E7DCC3", "#A8784A"], 4, cb)
    pon(figura("#D9C9A6", "sienta", sem=1), 2.0, 1.2, 0, 1, -1.9, cb); pon(figura("#A8784A", "sienta", sem=2), 4.4, 1.0, 0, 1, 2.2, cb)
    graba("origenes", [(-9, -27, 8.5), (-2, -26, 8), (5, -23, 7.5)], [(0, 6, 1.2), (0, 7, 1.4), (-1, 8, 1.6)], [44, 43, 42], 3, {"a": ["campamento"], "b": ["aldea"]})


def cabeza_glb(ruta, x, y, z, alto, g=0.0, col=None):
    """importa un escaneo y lo escala por altura"""
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ruta)); nuevos = [o for o in bpy.data.objects if o not in antes]
    bpy.context.view_layer.update(); mallas = [o for o in nuevos if o.type == "MESH"]
    pts = np.array([o.matrix_world @ Vector(c) for o in mallas for c in o.bound_box]); a, b = pts.min(0), pts.max(0); e = alto / (b[2] - a[2]); c = (a + b) / 2
    raiz = bpy.data.objects.new("raiz", None); bpy.context.scene.collection.objects.link(raiz)
    for o in nuevos:
        if o.parent is None: o.parent = raiz
    if col:
        for o in mallas: o.data.materials.clear(); o.data.materials.append(col)
    raiz.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(g, 4, "Z") @ Matrix.Scale(e, 4) @ Matrix.Translation((-c[0], -c[1], -a[2])); bpy.context.view_layer.update()
    return raiz


GLB = RAIZ / "blender" / "escaneos"


def laventa():
    limpia(); cielo(38, 215, nubes=.7, cenit="#5E8CA6", horizonte="#DDE0CE"); r = random.Random(5)
    f0 = lambda X, Y: np.where(((X / 430) ** 2 + ((Y + 60) / 620) ** 2) < 1, 1.6, -1.2) * 1.0
    def f(X, Y):
        q = (X / 430) ** 2 + ((Y + 60) / 620) ** 2 + .35 * (ruido2(X / 160 + 3, Y / 160, 4) - .5); return np.clip((1.15 - q) * 9, -2, 1.5) + .4 * ruido2(X / 30, Y / 30, 3) - .2 + np.clip((np.hypot(X, Y) - 1500) / 900, 0, 1) * 3
    rejilla(6000, 520, f, suelo("#6F6A3A", "#4C5C2A", "#8A7E4C", .7)); rejilla(9000, 2, lambda X, Y: X * 0, agua("#3A5A4C", .12, .3))
    t = estuco("#8E6F4E", "#64503A", .7, .3, 1); t2 = estuco("#A98C67", "#7C6446", .6, .3, 1); o = Obra()
    # Complejo C: gran construcción de tierra
    n = 64; vs, fs = [], []
    for j, (R, z) in enumerate(((66, 0), (58, 6), (56, 7), (47, 14), (45, 15), (34, 23), (32, 24), (20, 31), (14, 33.5), (0.1, 34))):
        for i in range(n):
            a = 2 * pi * i / n; q = R * (1 + (.045 * math.cos(a * 10) if 0 < j < 8 else 0)); k = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** .45; vs.append((q * k * math.cos(a), q * k * math.sin(a), z + 1.4))
    for j in range(9):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o.malla(vs, fs, t, True); o.escalera(0, -13, 1.4, 14, 58, 33, t2, n=60)
    o.caja(0, -205, 1.2, 150, 250, .5, t2)
    for x, y, a, b, h in ((-105, -190, 46, 210, 5), (105, -175, 60, 230, 8), (0, -350, 120, 34, 4), (-62, 0, 20, 80, 3.5), (0, 95, 92, 8, 2.2), (-46, 150, 8, 110, 2.2), (46, 150, 8, 110, 2.2), (0, 215, 60, 30, 5), (-40, -270, 30, 40, 4), (40, -90, 24, 30, 3)): o.tronco(x, y, 1.3, a, b, h, t, a - h * 1.6, b - h * 1.6)
    for k in range(22):  # columnas de basalto del patio norte
        for s in (-1, 1): o.cil(s * 46, 98 + k * 5, 3, .5, 3.2, roca("#5C5954"), n=6)
        o.cil(-44 + k * 4.2, 97, 3, .5, 3.2, roca("#5C5954"), n=6)
    for x, y, z, g in ((-105, -190, 6.2, 0), (105, -205, 9.2, 0), (105, -120, 9.2, 0), (0, -350, 5.2, 0), (-105, -120, 6.2, 0)): choza(o, x, y, g, 14, 9, 3.4, estuco("#B98F62", "#7A5638", .5, 1)) if False else (o.caja(x, y, z, 14, 9, 3.4, estuco("#B98F62", "#7A5638", .5, 1)), o.techo(x, y, z + 3.4, 14, 9, 6, paja()))
    for k in range(70):
        a = r.random() * 6.3; d = r.uniform(180, 400); x, y = d * math.cos(a) * .9, d * math.sin(a) * 1.25 - 60
        if abs(x) < 145 and -380 < y < 240: continue
        g = r.random() * 3; o.caja(x, y, 1.2, 6, 4.5, 2.4, estuco("#A07C52", "#6E5232", .6, 1), g=g); o.techo(x, y, 3.6, 6, 4.5, 3, paja(), g)
    o.cierra()
    bosque(1500, lambda q: (lambda x, y: (x, y) if float(f(np.float64(x), np.float64(y))) > .4 and not (abs(x) < 150 and -390 < y < 250) else None)(q.uniform(-560, 560), q.uniform(-760, 700)), ("fronda", "palma", "fronda"), f, (1.3, 2.6), 4)
    bosque(900, lambda q: (lambda x, y: (x, y) if .1 < float(f(np.float64(x), np.float64(y))) else None)(q.uniform(-2400, 2400), q.uniform(700, 2600)), ("fronda",), f, (4, 7), 5)
    gente(110, rect(-60, 60, -320, -80), sem=3, tocados=.1, z=lambda x, y: 1.7)
    if (GLB / "olmec_big2.glb").exists():
        for x in (-30, 0, 30): cabeza_glb(GLB / "olmec_big2.glb", x, 245, 1.5, 3, pi)
    graba("laventa", [(-190, -420, 95), (-150, -390, 78), (-95, -350, 60)], [(5, -60, 12), (5, -50, 12), (5, -30, 14)], [44, 43, 42], 3)


def cuicuilco():
    limpia(); cielo(28, 250, nubes=.5, cenit="#5B84A3", horizonte="#EBD9B6", sol=4.6, color_sol="#FFDCA8"); r = random.Random(6)
    def f(X, Y):
        lago = np.clip((Y - 210 + .25 * X) / 260, 0, 1) * -3; v = 620 * np.exp(-(((X + 1500) / 520) ** 2 + ((Y - 2600) / 480) ** 2)) + 260 * np.exp(-(((X - 900) / 700) ** 2 + ((Y - 3300) / 500) ** 2)); return lago + 1 + v + .8 * ruido2(X / 70, Y / 70, 4) + np.clip((Y - 1800) / 700, 0, 1) * 90 * ruido2(X / 500, Y / 500, 5)
    rejilla(8200, 520, f, suelo("#8A7E4A", "#5E6C32", "#A8955E", .6)); rejilla(9000, 2, lambda X, Y: X * 0, agua("#3E6468", .1, .3))
    t = piedra("#8E8172", "#6E6458", "#4F463C", 1.6, .7, .06); t2 = estuco("#A08B6C", "#746248", .6, .5, 1); o = Obra(); z = 1.2
    for R, R2, h in ((59, 53, 6), (47, 42, 5.5), (36, 32, 5), (26, 22.5, 4)):
        o.cil(0, 0, z, R, h, t, R2, 72, True); o.cil(0, 0, z + h - .02, R2, .1, t2, n=72); z += h
    for s in (-1, 1):  # rampas oriente y poniente
        vs = []; 
        for yy in (-6.5, 6.5): vs += [(s * 86, yy, 1), (s * 18, yy, 1), (s * 18, yy, z), (s * 25, yy, z)]
        o.malla(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (1, 0, 4, 5)], t2)
    o.cil(0, 0, z, 7, 1.4, t, 6.4, 40); o.cil(0, 0, z + 1.4, 3.6, .7, liso("#8E3324"), 3.4, 30)
    for k in range(80):
        a = r.random() * 6.3; d = r.uniform(85, 260); x, y = d * math.cos(a), d * math.sin(a)
        if y > 190 or (abs(y) < 14 and abs(x) < 120): continue
        g = r.random() * 3; zz = float(f(np.float64(x), np.float64(y))) - .2; o.caja(x, y, zz, 6, 4.5, 2.5, estuco("#A07C52", "#6E5232", .6, 1), g=g); o.techo(x, y, zz + 2.4, 6, 4.5, 3, paja(), g)
    o.cierra()
    bosque(700, lambda q: (lambda x, y: (x, y) if np.hypot(x, y) > 95 and y < 170 else None)(q.uniform(-520, 520), q.uniform(-300, 220)), ("fronda", "cipres", "pino"), f, (1, 2.1), 4)
    bosque(260, lambda q: (q.uniform(-400, 420), 215 - 0 + q.uniform(-14, 26)), ("tule",), lambda x, y: 0, (1.4, 2.4), 5)
    for i in range(24):
        for j in range(16): pon(arbol("maiz", r.randrange(5)), 95 + i * 2, -150 + j * 2.4, float(f(np.float64(95 + i * 2), np.float64(-150 + j * 2.4))), 1.1, r.random() * 6)
    gente(70, anillo(64, 95), sem=2, z=f); gente(14, anillo(7, 21), sem=5, z=lambda x, y: z)
    graba("cuicuilco", [(120, -205, 58), (85, -215, 50), (45, -215, 44)], [(0, 25, 8), (0, 25, 9), (0, 25, 10)], [44, 43, 42], 3)


def montealban():
    limpia(); cielo(42, 230, nubes=.6, cenit="#4F80AE", horizonte="#DDE3DC"); r = random.Random(7)
    def f(X, Y):
        q = np.maximum(np.abs(X) / 190, np.abs(Y) / 330); return -np.clip((q - 1) * 330, 0, 300) * (.6 + .5 * ruido2(X / 200, Y / 200, 4)) + np.clip((np.hypot(X, Y) - 3500) / 3000, 0, 1) * 900 * np.maximum(ruido2(X / 1700 + 5, Y / 1700, 6) - .15, 0) - .1
    rejilla(14000, 640, f, suelo("#8C7C4E", "#5F6B34", "#A08C5C", .3)); rejilla(700, 300, lambda X, Y: f(X, Y) + .02, suelo("#93855A", "#77803F", "#B09E70", 1), tamy=900)
    m = piedra("#A6977C", "#8B7D65", "#6B5F4C", 1.4, .6, .05); e = estuco("#D8CBAE", "#A08F70", .55, .4); rj = estuco(ROJO, "#6A2418", .5, .5); o = Obra(); p = estuco("#C9B994", "#9A8A66", .7, .2)
    o.caja(0, 0, 0, 175, 300, .4, p)
    def basam(x, y, a, b, h, n, g=0.0, templo=True, esc=.42):
        hh = h / n
        for k in range(n):
            o.tronco(x, y, k * hh, a - k * hh * 1.5, b - k * hh * 1.5, hh, m, a - (k + .7) * hh * 1.5, b - (k + .7) * hh * 1.5); o.caja(x, y, (k + 1) * hh - .5, a - (k + .5) * hh * 1.5, b - (k + .5) * hh * 1.5, .5, e)
        c, s = math.cos(g), math.sin(g); w, d = (a, b) if abs(s) < .5 else (b, a); top = d / 2 - (n - .3) * hh * .75
        o.escalera(x + s * top, y - c * top, 0, w * esc, h * 1.25, h, e, g=g, alfarda=m, wa=2)
        if templo:
            tw, td = w * .5, d * .32; o.caja(x, y, h, tw, td, 5, e, g=g); o.caja(x, y, h + 3.6, tw * 1.05, td * 1.1, 1.4, rj, g=g)
            for q in (-1, 0, 1): o.caja(x + s * td / 2 + c * q * tw * .26, y - c * td / 2 + s * q * tw * .26, h, tw * .15, .3, 3.2, liso("#22130C"), g=g)
    basam(0, 205, 190, 120, 12, 3, 0, False, .24); basam(0, -198, 130, 100, 16, 5, pi, True, .35)
    for x, y in ((-60, 215), (60, 215), (0, 240), (-60, 175), (60, 175)): o.caja(x, y, 12, 26, 20, 4, m); o.caja(x, y, 16, 16, 11, 4.6, e); o.caja(x, y, 19.4, 17, 12, 1.2, rj)
    for k in range(6): o.cil(-22 + k * 8.8, 156, 12, 1.1, 5, e, n=16); o.cil(-22 + k * 8.8, 161, 12, 1.1, 5, e, n=16)
    o.caja(0, 158.5, 17, 54, 9, .8, rj)
    for y, a, b, h, n, g in ((95, 34, 58, 8, 2, -pi / 2), (30, 30, 50, 7, 2, -pi / 2), (-40, 32, 56, 7, 2, -pi / 2), (-105, 34, 50, 8, 2, -pi / 2)): basam(100, y, a, b, h, n, g)
    for y, a, b, h, n, g in ((95, 40, 52, 9, 2, pi / 2), (10, 40, 78, 10, 2, pi / 2), (-90, 44, 58, 10, 2, pi / 2)): basam(-100, y, a, b, h, n, g)
    basam(4, 55, 40, 40, 8, 2, -pi / 2); basam(4, 5, 46, 52, 9, 2, pi / 2); basam(4, -45, 40, 40, 8, 2, -pi / 2)
    o.prisma([(0 + x * .7 + 6, -108 + y * .7) for x, y in ((-24, -16), (6, -26), (34, 4), (20, 24), (-18, 26))], 0, 8, m); o.caja(6, -106, 8, 15, 12, 4.4, e); o.caja(6, -106, 11.4, 16, 13, 1.2, rj)
    o.cierra(); o = Obra()
    for k in range(320):
        a = r.random() * 6.3; x, y = math.cos(a) * r.uniform(215, 420), math.sin(a) * r.uniform(350, 600); z = float(f(np.float64(x), np.float64(y)))
        o.caja(x, y, z - 6, 15, 13, 8, m); o.caja(x, y, z + 2, 8, 7, 3.2, estuco("#C7B188", "#8E7A56", .6, .7))
    o.cierra()
    bosque(1300, lambda q: (lambda x, y: (x, y) if abs(x) > 175 or abs(y) > 330 else None)(q.uniform(-900, 900), q.uniform(-900, 1100)), ("fronda", "seco", "organo"), f, (1.1, 2.4), 4)
    gente(190, rect(-72, 78, -140, 145, ((4, 5, 60, 160), (6, -106, 50, 50))), sem=4, tocados=.12)
    graba("montealban", [(-150, -330, 120), (-90, -330, 95), (-40, -310, 72)], [(10, 20, 0), (5, 30, 0), (0, 50, 0)], [46, 45, 44], 4)


def tumba():
    """corte de una tumba de tiro con bóveda. La profundidad de los tiros conocidos varía de unos 2 a 16 m"""
    limpia(); cielo(48, 160, nubes=.5, fuerza=.12, sol=3.4, cenit="#5B84A3", horizonte="#E8D9BC"); r = random.Random(8); o = Obra()
    # bloque de tierra con hueco: muros traseros y rellenos alrededor del perfil excavado (plano XZ, corte en y=0)
    estr = [("#6B4F30", 0, .7), ("#8A6238", .7, 2.2), ("#A67A48", 2.2, 5.2), ("#94683C", 5.2, 7.6), ("#7D5733", 7.6, 13)]
    m = Mat("corte"); g = m.nodo("ShaderNodeSeparateXYZ"); m.une(m.pos(), g.inputs[0]); mr = m.nodo("ShaderNodeMapRange", {1: -13., 2: 0., 3: 0., 4: 1.}); ad = m.nodo("ShaderNodeMath", operation="ADD"); m.une(g.outputs[2], ad.inputs[0]); ns = m.nodo("ShaderNodeMath", {1: 1.1}, operation="MULTIPLY"); m.une(m.ruido(.28, 4), ns.inputs[0]); m.une(ns.outputs[0], ad.inputs[1]); m.une(ad.outputs[0], mr.inputs[0])
    col = m.rampa(mr.outputs[0], [(0, "#4F3A26"), (.38, "#5E452B"), (.42, "#8A5F37"), (.62, "#9A6E42"), (.66, "#B08654"), (.86, "#A87C4A"), (.9, "#6E4F2E"), (.96, "#3F2E1C")]); col = m.mezcla(col, "#2E2216", m.rampa(m.ruido(1.5, 8), [(.5, (0, 0, 0, 1)), (.85, (.6, .6, .6, 1))])); m.color(col).relieve(m.ruido(3, 9, rug=.7), .8, .1).pon(rug=1); tierra = m.m
    R = 40; prof = 8.2
    # perfil: tiro de 1.3 m de ancho; dos cámaras abovedadas
    camI = [(-.65, -prof)] + [(-3.6 + 2.6 * math.cos(a), -prof + 2.3 * math.sin(a)) for a in np.linspace(.0, pi, 16)][0:0]
    def boveda(cx, rx, rz): return [(cx + rx * math.cos(a), -prof + rz * math.sin(a)) for a in np.linspace(0, pi, 18)]
    izq, der = boveda(-3.5, 2.55, 2.2), boveda(3.5, 2.55, 2.2)
    # contorno de la mitad izquierda y derecha del macizo frontal
    ti = 1.15
    I = [(-R, 0), (-R, -14), (0, -14), (0, -prof), (-6.05, -prof)] + izq[::-1][1:-1] + [(-.95, -prof + .02), (-.95, -prof + ti), (-.65, -prof + ti), (-.65, 0)]
    D = [(R, 0), (.65, 0), (.65, -prof + ti), (.95, -prof + ti), (.95, -prof + .02)] + der[1:-1] + [(6.05, -prof), (0, -prof), (0, -14), (R, -14)]
    from mathutils.geometry import tessellate_polygon
    for P in (I, D):
        tr = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in P]]); o.malla([(p[0], 0, p[1]) for p in P], [tuple(t) for t in tr], tierra)
    # interior: tiro y bóvedas en profundidad
    n = 20; vs, fs = [], []
    for z in (0, -prof):
        for i in range(n + 1): a = pi * i / n; vs.append((.65 * math.cos(a), .65 * math.sin(a), z))
    o.malla(vs, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], tierra, True)
    for cx in (-3.5, 3.5):
        vs, fs = [], []; a1, b1 = 18, 10
        for j in range(b1 + 1):
            ph = pi / 2 * j / b1
            for i in range(a1 + 1):
                a = pi * i / a1; vs.append((cx + 2.55 * math.cos(a) * math.cos(ph), 2.4 * math.sin(ph) * (math.sin(a) * .25 + .75), -prof + 2.2 * math.sin(a) * math.cos(ph)))
        for j in range(b1):
            for i in range(a1): fs.append((j * (a1 + 1) + i, j * (a1 + 1) + i + 1, (j + 1) * (a1 + 1) + i + 1, (j + 1) * (a1 + 1) + i))
        o.malla(vs, fs, tierra, True)
    o.malla([(-6.2, 0, -prof), (6.2, 0, -prof), (6.2, 3, -prof), (-6.2, 3, -prof)], [(0, 1, 2, 3)], tierra); o.malla([(-1.6, .75, -prof), (1.6, .75, -prof), (1.6, .75, -prof + 1.4), (-1.6, .75, -prof + 1.4)], [(0, 1, 2, 3)], tierra)
    for s in (-1, 1): o.caja(s * .8, .9, -prof, .34, 1.8, ti, tierra) if False else None
    # superficie
    o.malla([(-R, 0, 0), (-.65, 0, 0), (-.65, 60, 0), (-R, 60, 0)], [(0, 1, 2, 3)], suelo("#6B6A34", "#59662E", "#8E7E4A", 3)); o.malla([(.65, 0, 0), (R, 0, 0), (R, 60, 0), (.65, 60, 0)], [(0, 1, 2, 3)], suelo("#6B6A34", "#59662E", "#8E7E4A", 3)); o.malla([(-.66, .65, 0), (.66, .65, 0), (.66, 60, 0), (-.66, 60, 0)], [(0, 1, 2, 3)], suelo("#6B6A34", "#59662E", "#8E7E4A", 3))
    for x, y, a, rd in ((-5.5, 5, 5, 0), (5.8, 6, 5.4, 1), (-13, 9, 5.5, 1), (14, 11, 6, 0), (0, 15, 6, 0)): choza(o, x, y, 0, a, 4, redonda=bool(rd))
    # ofrenda: vasijas, figuras huecas, caracoles; los difuntos se sugieren con esteras
    bar = [liso("#A6522C", .35, var=.4), liso("#7E3A22", .35, var=.4), liso("#C9A173", .5, var=.4), liso("#3E2A1E", .4)]
    for cx in (-3.5, 3.5):
        for k in range(2): o.caja(cx + (-.6 + 1.2 * k), 1.0, -prof, .62, 1.7, .1, paja("#B79A5C", "#7A6234", 2)); o.esfera(cx + (-.6 + 1.2 * k), 1.0, -prof + .2, .24, estuco("#C9B48C", "#8C7850", .6, 4), 1, 3.0, .75, 14, 8)
        for k in range(12):
            a = r.uniform(.1, pi - .1); x, y = cx + 2.0 * math.cos(a) * r.uniform(.8, 1.05), .25 + 1.6 * math.sin(a) * r.uniform(.6, 1); e = r.uniform(.8, 1.3); b = r.choice(bar)
            if abs(x - cx) < 1.1 and y > .3: y = .28; 
            o.giro(x, y, -prof, [(.1 * e, 0), (.2 * e, .1 * e), (.22 * e, .22 * e), (.11 * e, .34 * e), (.15 * e, .42 * e)], b, 16)
    def fig(x, y, z, e, m1):  # figura hueca estilizada, sentada
        o.esfera(x, y, z + .22 * e, .2 * e, m1, 1, .85, 1.1, 14, 9); o.esfera(x, y, z + .56 * e, .13 * e, m1, .85, .9, 1.35, 14, 9)
        for q in (-1, 1): o.tubo((x + q * .1 * e, y - .05, z + .06 * e), (x + q * .2 * e, y - .3 * e, z + .06 * e), .055 * e, m1); o.tubo((x + q * .18 * e, y, z + .36 * e), (x + q * .2 * e, y - .2 * e, z + .18 * e), .04 * e, m1)
        o.caja(x, y - .02, z + .7 * e, .26 * e, .1 * e, .05 * e, m1)
    def perro(x, y, z, e, m1, g):
        o.esfera(x, y, z + .2 * e, .2 * e, m1, 1.35, .95, .9, 14, 9); o.esfera(x + g * .28 * e, y, z + .34 * e, .1 * e, m1, 1.3, .9, .95, 12, 8); o.tubo((x + g * .33 * e, y, z + .32 * e), (x + g * .47 * e, y, z + .3 * e), .05 * e, m1, .03 * e)
        for sx in (-.16, .16):
            for sy in (-.09, .09): o.tubo((x + sx * e, y + sy * e, z), (x + sx * e, y + sy * e, z + .14 * e), .045 * e, m1)
        for q in (-1, 1): o.tubo((x + g * .24 * e, y + q * .05 * e, z + .4 * e), (x + g * .22 * e, y + q * .07 * e, z + .5 * e), .03 * e, m1, .008)
        o.tubo((x - g * .25 * e, y, z + .28 * e), (x - g * .34 * e, y, z + .4 * e), .03 * e, m1, .015)
    fig(-4.9, .5, -prof, 1.25, bar[0]); fig(-2.1, .45, -prof, 1.1, bar[2]); perro(-3.5, .3, -prof, 1.2, bar[0], 1); fig(2.2, .5, -prof, 1.2, bar[1]); fig(4.9, .45, -prof, 1.3, bar[0]); perro(3.6, .3, -prof, 1.2, bar[1], -1)
    for x in (-.3, .2): o.giro(x, .3, -prof, [(.1, 0), (.17, .1), (.09, .3), (.12, .36)], bar[0], 14)
    o.cierra()
    bosque(60, lambda q: (q.uniform(-34, 34), q.uniform(18, 55)), ("fronda", "nopal", "organo"), esc=(.9, 1.6)); bosque(14, lambda q: (q.uniform(-20, 20), q.uniform(1.5, 8)), ("maguey",), esc=(.5, .9))
    gente(9, rect(-7, 7, 1.6, 9, ((-5.5, 5, 6.5, 6), (5.8, 6, 6.5, 6.5), (0, .6, 2.6, 2))), ["#D9C9A6", "#A8784A", "#7A3B2A"], 4)
    for x in (-3.5, 3.5): foco((x, -1.2, -prof + 1.9), (x, 1, -prof), 85, "#FFC27A", .8); foco((x, .5, -prof + 1.6), None, 16, "#FFB060", .2, "POINT")
    foco((0, -9, -2), (0, 0, -5), 420, "#FFEBD2", 6)
    graba("tumba", [(1.5, -17, 1.0), (.3, -14, -3.6), (-2.3, -8.4, -6.6)], [(0, 1, -.6), (-.6, .8, -4.6), (-3.1, .8, -7.7)], [44, 43, 42], 5, luces=5)


def guachimontones():
    limpia(); cielo(36, 225, nubes=.55, cenit="#4F80A6", horizonte="#E5DEC4"); r = random.Random(9)
    def f(X, Y): return np.clip((Y - 330) / 300, 0, 1) * -8 * (np.abs(X) < 9e9) + np.clip((np.hypot(X, Y - 300) - 1700) / 1700, 0, 1) * 520 * np.maximum(ruido2(X / 900 + 8, Y / 900, 6) - .12, 0) + 1.2 * ruido2(X / 60, Y / 60, 4)
    rejilla(8000, 480, f, suelo("#8F8048", "#66702F", "#AC9A5E", .5)); rejilla(9000, 2, lambda X, Y: X * 0 - 2.5, agua("#3E6468", .1, .3)); o = Obra(); m = piedra("#94826A", "#776853", "#54493B", 1.2, .5, .06); t = estuco("#C09A68", "#8E6B42", .6, .5); t2 = estuco("#B07A4C", "#7E5633", .55, .4)
    def circulo(cx, cy, R, rp, h, nesc, npl):
        o.cil(cx, cy, .9, R, .5, t2, n=80)
        for k in range(nesc): rr = rp * (1 - k / nesc * .86); o.cil(cx, cy, 1.4 + k * h / nesc, rr, h / nesc - .02, m if k % 2 else t, rr - .15, 64)
        for q in range(4): a = q * pi / 2 + .3; o.escalera(cx - math.sin(a) * -rp * .16, cy - math.cos(a) * rp * .16, 1.4, rp * .22, rp * .86, h, t, g=a, n=nesc) if False else None
        zt = 1.4 + h; o.cil(cx, cy, zt, rp * .15, .5, m, n=30); o.cil(cx, cy, zt, .22, 11, madera(), .14, 10)
        # anillo y plataformas
        r0, r1 = R * .66, R * .97; vs, fs = [], []; n = 96
        for (rr, z) in ((r0 - 1.2, 1.4), (r0, 3), (r1, 3), (r1 + 1.6, 1)):
            for i in range(n): vs.append((cx + rr * math.cos(2 * pi * i / n), cy + rr * math.sin(2 * pi * i / n), z))
        for j in range(3):
            for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        o.malla(vs, fs, t)
        for k in range(npl):
            a = 2 * pi * k / npl + .2; rr = (r0 + r1) / 2; x, y = cx + rr * math.cos(a), cy + rr * math.sin(a); g = a - pi / 2; w = 2 * pi * rr / npl * .62; d = (r1 - r0) * .86
            o.tronco(x, y, 2.9, w, d, 2.2, m, w - 1, d - 1, g=g); o.escalera(x - math.cos(a) * d * .42, y - math.sin(a) * d * .42, 2.9, w * .35, 2.4, 2.2, t, g=a + pi / 2 + pi, n=6) if False else None
            o.caja(x, y, 5.1, w * .6, d * .5, 2.8, t2, g=g); o.dos_aguas(x, y, 7.9, w * .6, d * .5, w * .55, paja(), g, .8); o.caja(x - math.cos(a) * d * .26, y - math.sin(a) * d * .26, 5.1, 1.6, .3, 2.2, liso("#20130C"), g=g)
    circulo(0, 0, 63, 21, 17, 15, 10); circulo(-104, 66, 52, 17, 10, 12, 8); circulo(100, 72, 34, 10, 6, 8, 8)
    for s in (-1, 1): o.tronco(-22 + s * 7.5, 118, 1, 9, 84, 2.6, m, 7, 82)
    o.caja(-22, 118, .9, 9, 84, .3, t2)
    for k in range(60):
        x, y = r.uniform(-330, 330), r.uniform(-200, 300)
        if np.hypot(x, y) < 80 or np.hypot(x + 104, y - 66) < 66 or np.hypot(x - 100, y - 72) < 48 or abs(x + 22) < 25: continue
        g = r.random() * 3; o.caja(x, y, 1, 6, 4.4, 2.4, estuco("#A07C52", "#6E5232", .6, 1), g=g); o.techo(x, y, 3.3, 6, 4.4, 3, paja(), g)
    o.cierra()
    bosque(900, lambda q: (lambda x, y: (x, y) if np.hypot(x, y) > 85 and np.hypot(x + 104, y - 66) > 68 and np.hypot(x - 100, y - 72) > 50 and abs(x + 22) > 20 else None)(q.uniform(-700, 700), q.uniform(-260, 420)), ("fronda", "seco", "fronda", "organo"), f, (1.1, 2.3), 4)
    gente(80, anillo(23, 39), sem=2, z=lambda x, y: 1.4, tocados=.1); gente(30, anillo(19, 32, -104, 66), sem=6, z=lambda x, y: 1.4)
    graba("guachimontones", [(-60, -175, 95), (-20, -170, 78), (25, -155, 64)], [(-10, 25, 0), (-8, 25, 2), (-5, 25, 3)], [46, 45, 44], 3)


def xochicalco():
    limpia(); cielo(30, 245, nubes=.6, cenit="#4F7FA8", horizonte="#E8D6B4", sol=4.6, color_sol="#FFE3BC"); r = random.Random(11)
    def f(X, Y):
        d = np.maximum(np.abs(X) / 1.0, np.abs(Y + 20) / 1.25); esc = np.clip(d - 75, 0, 260); k = np.floor(esc / 24) + np.clip((esc / 24 % 1) * 5 - 4, 0, 1); return -k * 9.5 + np.clip((np.hypot(X, Y) - 1200) / 1800, 0, 1) * 480 * np.maximum(ruido2(X / 800 + 5, Y / 800 + 4, 6) - .15, 0) - .1
    rejilla(7000, 420, f, suelo("#857647", "#61692F", "#A2905A", .5)); rejilla(720, 420, lambda X, Y: f(X, Y) + .03, suelo("#94825A", "#77763E", "#B09E70", 1.2)); o = Obra(); m = piedra("#A2937A", "#867860", "#63573F", 1.2, .5, .05); e = estuco("#D9CCAF", "#A39272", .5, .5); rj = estuco(ROJO, "#6A2418", .5, .6)
    o.caja(0, -10, 0, 128, 150, .4, estuco("#C6B690", "#94835F", .7, .2))
    # Pirámide de las Serpientes Emplumadas: talud esculpido, tablero y cornisa volada
    rel = piedra("#8E5140", "#7A4234", "#4F2A22", 1.5, .75, .03); cl = estuco("#D9C9A4", "#A08C66", .4, 1.5); vd = estuco("#5E8672", None, .4, 1.5)
    for g, L, D in ((0, 21, 18.6), (pi, 21, 18.6), (pi / 2, 18.6, 21), (-pi / 2, 18.6, 21)):
        ca, sa = math.cos(g), math.sin(g)
        def P(u, z, sal=.12): v = -(D / 2 - 1.6 * z / 4.3) - sal; return (ca * u - sa * v, sa * u + ca * v, z + .4)
        for s in (-1, 1):
            if g == 0: tr = [(s * (5.2 + q * (L / 2 - 6.4) / 30), 2.0 + .95 * math.sin(q / 30 * 2 * pi * 1.0)) for q in range(31)]
            else: tr = [(s * (.7 + q * (L / 2 - 2.0) / 40), 2.0 + 1.15 * math.sin(q / 40 * 2 * pi * 1.5)) for q in range(41)]
            for (a, b), (c, d) in zip(tr[:-1], tr[1:]): o.tubo(P(a, b), P(c, d), .34, cl, n=8); o.tubo(P(a, b, .3), P(c, d, .3), .14, vd, n=6)
            hu, hz = tr[-1]; o.esfera(*P(hu, hz, .15), .62, cl, 1.2, 1.2, .8, 12, 8); o.esfera(*P(hu + s * .15, hz + .15, .6), .16, vd, n=8, m=6)
            for q in range(6): o.tubo(P(hu, hz), P(hu - s * (.5 + .1 * q), hz + 1.2 - q * .16), .11, vd, .05, 6)
            for q in range(4, len(tr) - 3, 6): a, b = tr[q]; o.tubo(P(a, b + .2), P(a + s * .55, b + 1.0), .1, cl, .16, 6); o.tubo(P(a, b + .2), P(a + s * .2, b + 1.1), .1, vd, .14, 6)
        o.caja(*P(0, .0, .02)[:2], .4, L if g in (0, pi) else .3, .3 if g in (0, pi) else L, .35, cl)
    o.tronco(0, 0, .4, 21, 18.6, 4.3, rel, 17.8, 15.4); o.caja(0, 0, 4.7, 18.6, 16.2, 1.5, rel); o.tronco(0, 0, 6.2, 18.8, 16.4, .9, m, 20.4, 18); o.tronco(0, 0, 7.1, 15, 12.6, 2.4, rel, 14, 11.6); o.caja(0, 0, 9.5, 14.8, 12.4, .6, m); o.caja(0, 0, 10.1, 13, 10.6, 3.4, e); o.caja(0, 0, 13.4, 14, 11.6, 1, rj); o.escalera(0, -7.6, .4, 8, 6.6, 6.7, e, alfarda=m); o.caja(0, -5.4, 10.1, 4, .4, 2.8, liso("#20130C"))
    def templo(x, y, a, b, h, g, w=.4):
        o.tronco(x, y, .3, a, b, h, m, a - h * .8, b - h * .8); c, s = math.cos(g), math.sin(g); d = b if abs(s) < .5 else a; ww = a if abs(s) < .5 else b; o.escalera(x + s * (d / 2 - h * .4), y - c * (d / 2 - h * .4), .3, ww * w, h * 1.0, h, e, g=g, alfarda=m); o.caja(x, y, h + .3, a * .5, b * .5, 4, e); o.caja(x, y, h + 3.6, a * .54, b * .54, 1.1, rj); o.caja(x + s * d * .26, y - c * d * .26, h + .3, 2.4 if abs(s) < .5 else .4, .4 if abs(s) < .5 else 2.4, 2.8, liso("#20130C"))
    templo(-44, 0, 26, 36, 6, pi / 2); templo(44, 6, 26, 40, 6, -pi / 2); templo(0, 52, 44, 26, 8, 0); templo(-40, -62, 24, 24, 5, pi / 2); templo(42, -62, 24, 26, 5, -pi / 2)
    for q in (-1, 1): o.cil(q * 5.2, 36.5, .4, .7, 4.8, e, n=14)
    for lv in range(1, 9):  # muros de las terrazas y casas
        D = 75 + lv * 24
        for s in (-1, 1):
            o.caja(0, -20 + s * (D * 1.25 - 1), -lv * 9.5 - .5, D * 2, 2.4, 9.8, m); o.caja(s * (D - 1), -20, -lv * 9.5 - .5, 2.4, D * 2.5, 9.8, m)
        for k in range(26):
            a = r.random() * 4; t = r.uniform(-.93, .93); dd = D + 12; x, y = ((dd - 2, t * D * 1.25) if a < 1 else (-dd + 2, t * D * 1.25) if a < 2 else (t * D, dd * 1.25 - 4) if a < 3 else (t * D, -dd * 1.25 + 4)); y -= 20
            if abs(x) < 10: continue
            o.caja(x, y, -lv * 9.5 - .3, 9, 7, 3.4, e if r.random() < .6 else m); o.caja(x, y, -lv * 9.5 + 3, 9.4, 7.4, .4, rj)
    for lv in range(1, 9): o.escalera(0, -20 - (75 + (lv - 1) * 24) * 1.25 + 1, -lv * 9.5, 9, 11, 9.5, e, alfarda=m)
    o.cierra(); fz = lambda x, y: f(np.float64(x), np.float64(y))
    bosque(900, lambda q: (lambda x, y: (x, y) if max(abs(x), abs(y + 20) / 1.25) > 260 else None)(q.uniform(-800, 800), q.uniform(-700, 900)), ("fronda", "seco", "organo"), fz, (1.1, 2.4), 4); bosque(130, lambda q: (lambda x, y: (x, y) if max(abs(x), abs(y + 20) / 1.25) > 88 else None)(q.uniform(-250, 250), q.uniform(-300, 260)), ("fronda", "maguey", "nopal"), fz, (.8, 1.3), 5)
    gente(80, rect(-28, 28, -80, 34, ((0, -2, 26, 26),)), sem=3, tocados=.15, z=lambda x, y: .4)
    graba("xochicalco", [(-34, -58, 20), (-24, -56, 17), (-13, -52, 14)], [(0, 0, 4.5), (0, 0, 4.8), (0, 0, 5.2)], [44, 43, 42], 4)
    graba("xochicalco_aerea", [(-230, -420, 130), (-170, -400, 112), (-110, -370, 92)], [(0, -30, -10), (0, -30, -8), (0, -25, -6)], [44, 43, 42], 3)


def tula():
    limpia(); cielo(22, 222, nubes=.65, cenit="#50789C", horizonte="#EDD2A6", sol=4.6, color_sol="#FFD9A8"); r = random.Random(12)
    f = cerros(700, 190, 420, 6); rejilla(5200, 380, f, suelo("#8C7A4C", "#6E6C38", "#A8935E", .6)); o = Obra(); m = piedra("#9B8A70", "#7E6F58", "#5A4E3C", 1.1, .5, .05); e = estuco("#D9CCAF", "#A39272", .5, .5); rj = estuco(ROJO, "#6A2418", .5, .6); p = estuco("#C6B690", "#94835F", .7, .2)
    o.caja(0, -70, 0, 190, 190, .4, p); z = .4
    for k in range(5): a = 38 - k * 3.4; o.tronco(0, 0, z, a, a, 1.2, m, a - 1, a - 1); o.caja(0, 0, z + 1.2, a - .5, a - .5, .9, rj if k % 2 else e); z += 2.05
    o.escalera(0, -11.6, .4, 9, 9, z - .4, e, alfarda=m); o.caja(0, 0, z, 23, 23, .25, p); z += .25; zt = z
    for x in (-6.6, -2.2, 2.2, 6.6):
        for y in (3.0, 6.8): o.caja(x, y, zt, .95, .95, 5, rj)
    for s in (-1, 1): o.cil(s * 3.2, -7, zt, .75, 5, e, n=18)
    # templo: techo que se levanta al final (colección aparte)
    ct = coleccion("techo"); q = Obra(ct); q.caja(0, 1.2, zt + 4.95, 20, 17.5, .8, madera()); q.caja(0, 1.2, zt + 5.7, 21, 18.5, .5, e); q.caja(0, 1.2, zt + 6.2, 20.4, 18, .7, rj)
    for k in range(15): q.caja(-9.8 + k * 1.4, -7.4, zt + 6.9, .5, .4, .9, e)
    q.caja(0, 9.6, zt, 19, .8, 5, e)
    for s in (-1, 1): q.caja(s * 9.4, 2, zt, .8, 15, 5, e)
    q.cierra()
    # vestíbulo de columnas al frente y Palacio Quemado
    for i in range(18):
        for j in range(3): o.caja(-46 + i * 5.4, -30 - j * 5, .4, 1, 1, 4.6, rj if (i + j) % 2 else e) if abs(-46 + i * 5.4) > 6.5 else None
    for s in (-1, 1): o.caja(s * 29, -35, 5, 44, 15, .8, e); o.caja(s * 29, -35, 5.8, 45, 16, .5, rj)
    for i in range(7):
        for j in range(6): o.cil(-72 + i * 6, -14 + j * 6, .4, .7, 4.5, e, n=12)
    o.caja(-54, 1, 4.9, 46, 40, .7, e); o.caja(-54, 1, 5.6, 47, 41, .5, rj)
    for x, y, a, b, h, g in ((88, -70, 60, 60, 12, -pi / 2), (0, -160, 70, 26, 4, pi), (-96, -80, 22, 80, 5, pi / 2)):
        o.tronco(x, y, .3, a, b, h, m, a - h, b - h); o.caja(x, y, h + .3, a * .4, b * .4, 5, e); o.caja(x, y, h + 4.6, a * .43, b * .43, 1.2, rj)
        c, s = math.cos(g), math.sin(g); d = a if abs(s) > .5 else b; o.escalera(x + s * (d / 2 - h / 2), y - c * (d / 2 - h / 2), .3, 10, h, h, e, g=g, alfarda=m)
    for k in range(150):
        a = r.random() * 6.3; d = r.uniform(170, 560); x, y = d * math.cos(a), d * math.sin(a) - 40; casas_patio(o, x, y, 24, 20, r, 3)
    o.cierra()
    ba = piedra("#8F8272", "#7B6E60", "#4C433A", 1.6, 1.15, .012); antes = set(bpy.data.objects)
    bas = piedra("#7F6F5E", "#5F5246", "#94836E", 2.2, .5, .02)
    for x in (-6.6, -2.2, 2.2, 6.6): cabeza_glb(GLB / "atlante.glb", x, -2.2, zt, 4.6, 0, bas)
    for ob in set(bpy.data.objects) - antes:
        if ob.type == "MESH": ob.data.materials.clear(); ob.data.materials.append(ba)
    bosque(500, anillo(180, 900), ("fronda", "nopal", "maguey", "seco"), f, (1, 2), 4); gente(90, rect(-60, 70, -150, -48, ((0, -100, 6, 6),)), sem=4, tocados=.15, z=lambda x, y: .4); gente(5, rect(-4, 4, -10, -5), sem=5, tocados=1, z=lambda x, y: zt)
    graba("tula", [(-8.5, -27, 12.2), (-5, -26, 12.8), (-1, -24, 13.4)], [(0, 0, 13.0), (0, 0, 13.2), (0, 0, 13.4)], [52, 50, 48], 4, {"a": ["techo"], "b": []})
    graba("tula_aerea", [(-120, -190, 70), (-90, -190, 60), (-55, -180, 48)], [(-5, -10, 4), (-5, -10, 5), (-4, -8, 6)], [42, 41, 40], 3, {"a": ["techo"]})


def chichen():
    limpia(); cielo(44, 205, nubes=.75, cenit="#3F80B8", horizonte="#D7E4E6", sol=4.4); r = random.Random(13); rejilla(6000, 260, lambda X, Y: 3 * ruido2(X / 300, Y / 300, 3) - 2.2 + np.clip((np.hypot(X, Y) - 400) / 300, 0, 1) * 1.5, suelo("#6E7A3C", "#4C6428", "#8E8A52", .8)); o = Obra(); m = piedra("#C2B69C", "#A89B80", "#7C705A", 1.0, .5, .05); e = estuco("#E3DAC2", "#B0A284", .45, .4); rj = estuco("#A23B28", "#6A2418", .45, .5); p = estuco("#D2C8AC", "#A0957A", .7, .15)
    o.caja(0, 20, .2, 330, 330, .5, p); z = .7
    for k in range(9):
        a = 55.3 - k * 4.35; h = 24 / 9; o.tronco(0, 0, z, a, a, h, e, a - 1.1, a - 1.1)
        for s in (-1, 1):
            for t in range(-4, 5):
                if abs(t) < 1: continue
                w = a * .085; o.caja(s * (a / 2 - .42), t * a * .105, z + h * .52, .35, w, h * .36, rj); o.caja(t * a * .105, s * (a / 2 - .42), z + h * .52, w, .35, h * .36, rj)
        z += h
    for g in range(4): a = g * pi / 2; o.escalera(math.sin(a) * 9.6, -math.cos(a) * 9.6, .7, 8.8, 18.2, 24, m, g=a, n=60, alfarda=e, wa=1.1)
    o.caja(0, 0, z, 17, 15, 5.4, e); o.caja(0, 0, z + 3.4, 17.6, 15.6, .5, rj); o.caja(0, 0, z + 5.2, 17.8, 15.8, .7, rj)
    for g in range(4): a = g * pi / 2; o.caja(math.sin(a) * 8.0, -math.cos(a) * 7.0, z, 4.4 if g % 2 == 0 else 1.2, 1.2 if g % 2 == 0 else 2.2, 3, liso("#1E130D"))
    for s in (-1, 1): o.cil(s * 1.2, -7.7, z, .5, 3, e, n=16)
    for k in range(9): o.caja(-7.6 + k * 1.9, -7.6, z + 5.9, .8, .4, 1.2, e)
    for s in (-1, 1):  # cabezas de serpiente
        o.caja(s * 5.0, -29.6, .7, 1.2, 3.2, 1.5, m); o.tronco(s * 5.0, -31.6, 1.0, 1.1, 1.6, 1.0, m, .8, 1.0)
    # Templo de los Guerreros y Mil Columnas (oriente)
    x0, y0 = 112, 30; zz = .7
    for k in range(4): a = 42 - k * 5; o.tronco(x0, y0, zz, a, a, 2.6, e, a - 1.4, a - 1.4); o.caja(x0, y0, zz + 1.5, a - .5, a - .5, .7, rj); zz += 2.7
    o.escalera(x0 - 13, y0, .7, 11, 12, zz - .7, m, g=-pi / 2, alfarda=e); o.caja(x0 + 2, y0, zz, 22, 22, 5.5, e); o.caja(x0 + 2, y0, zz + 4.6, 23, 23, 1, rj)
    for i in range(4):
        for j in range(14): o.caja(x0 - 28 - i * 4.5, y0 - 34 + j * 5, .7, 1, 1, 4.4, e)
    for i in range(16):
        for j in range(6): o.cil(x0 - 24 + i * 5, y0 - 44 - j * 6, .7, .55, 4.4, e, n=12)
    o.caja(x0 + 14, y0 - 59, 5.1, 84, 36, .8, e); o.caja(x0 - 35, y0, 5.1, 19, 72, .8, e)
    # Juego de pelota (poniente) y plataformas
    for s in (-1, 1): o.tronco(-128 + s * 26, 60, .5, 18, 96, 8, m, 16, 95); o.caja(-128 + s * 16, 60, .5, 6, 96, 1.6, m)
    o.caja(-128, 116, .5, 30, 12, 5, e); o.caja(-128, 4, .5, 30, 10, 4, e); o.caja(-97, 14, 8.5, 12, 12, 5, e); o.caja(-97, 14, 12.6, 12.6, 12.6, 1, rj)
    for x, y, a in ((-20, 92, 25), (18, 84, 13), (0, -70, 14)): o.tronco(x, y, .7, a, a, 2.2, e, a - .4, a - .4); o.caja(x, y, 2.3, a + .3, a + .3, .5, rj)
    for k in range(50):
        a = r.random() * 6.3; d = r.uniform(230, 420); x, y = d * math.cos(a), d * math.sin(a); choza(o, x, y, r.random() * 3, 7, 4.6, 2.4, redonda=False)
    o.cierra()
    bosque(3400, lambda q: (lambda x, y: (x, y) if max(abs(x), abs(y - 20)) > 176 else None)(q.uniform(-760, 760), q.uniform(-330, 1100)), ("fronda",), esc=(1.5, 2.7), sem=4); bosque(1300, lambda q: (q.uniform(-1700, 1700), q.uniform(1050, 2700)), ("fronda",), esc=(3.6, 6), sem=6)
    gente(200, rect(-90, 80, -150, 150, ((0, 0, 72, 72), (-20, 92, 28, 28), (18, 84, 16, 16), (0, -70, 18, 18))), sem=4, tocados=.12, z=lambda x, y: .7)
    graba("chichen", [(-92, -118, 40), (-76, -125, 32), (-56, -130, 24)], [(6, 0, 9), (6, 0, 10), (5, 0, 11)], [42, 41, 40], 4)


def yacatas():
    limpia(); cielo(26, 262, nubes=.7, cenit="#4F7C9C", horizonte="#E9DCC0", sol=4.4, color_sol="#FFE6C2"); r = random.Random(14)
    def f(X, Y): return np.where(Y < 130, 0, 0) - np.clip((np.abs(X) - 215) / 120, 0, 1) * 16 - np.clip((Y - 118) / 160, 0, 1) * 34 - np.clip((-118 - Y) / 60, 0, 1) * 6 + np.clip((np.hypot(X, Y - 400) - 1900) / 1500, 0, 1) * 620 * np.maximum(ruido2(X / 900 + 9, Y / 900 + 2, 6) - .1, 0) + np.exp(-(((X - 420) / 160) ** 2 + ((Y - 1300) / 160) ** 2)) * 150 - .1
    rejilla(8000, 520, f, suelo("#7A7440", "#4F6530", "#988A54", .6)); rejilla(9000, 2, lambda X, Y: X * 0 - 30, agua("#3F6A72", .1, .3)); m = piedra("#7E7468", "#655C52", "#453E36", 1.0, .45, .05); m2 = piedra("#8E8272", "#736859", "#4C443A", 1.4, .6, .05); p = estuco("#B49C74", "#846E4C", .7, .2, 1); ma = madera("#6A4526", "#3A2413"); rj = estuco("#8E3324", "#5E2016", .5, .6, 1)
    ca, cb = coleccion("base"), coleccion("yac"); o = Obra(ca); o.caja(0, 0, -13, 424, 236, 13, m2); o.caja(0, 0, 0, 422, 234, .2, p); o.cierra(); o = Obra(cb)
    for q in range(5):
        x = -148 + q * 74; n = 12; h = 12 / n
        for k in range(n):
            d = k * .95; o.caja(x, 14, .2 + k * h, 62 - d * 2, 22 - d * 1.5, h, m if k % 2 else m2); o.caja(x, -9, .2 + k * h, 20 - d * 1.35, 40 - d * 1.2, h, m if k % 2 else m2); o.cil(x, -32, .2 + k * h, 14.5 - d * .95, h, m if k % 2 else m2, 14.5 - d * .95 - .1, 40)
        o.cil(x, -32, 12.2, 3.6, 3.2, rj, n=18); o.giro(x, -32, 15.1, [(5, 0), (3.2, 3.2), (.1, 7.5)], paja("#8E7A50", "#4E4028"), 24)
        o.caja(x, 14, 12.2, 11, 4.4, 2.6, rj); o.techo(x, 14, 14.8, 11, 4.4, 4.6, paja("#8E7A50", "#4E4028"))
    o.cierra(); o = Obra(ca)
    for k in range(120):
        x, y = r.uniform(-420, 420), r.uniform(150, 330) if r.random() < .75 else r.uniform(-230, -150); zz = float(f(np.float64(x), np.float64(y)))
        if zz < -28: continue
        g = r.random() * 3; o.caja(x, y, zz - .5, 6.5, 4.6, 3, ma, g=g); o.techo(x, y, zz + 2.5, 6.5, 4.6, 3.6, paja("#8E7A50", "#4E4028"), g)
    for s in (-1, 1): o.caja(s * 178, 90, .2, 18, 9, 4, rj); o.techo(s * 178, 90, 4.2, 18, 9, 6, paja("#8E7A50", "#4E4028"))
    o.cierra(); fz = lambda x, y: f(np.float64(x), np.float64(y))
    bosque(1100, lambda q: (lambda x, y: (x, y) if (abs(x) > 222 or abs(y) > 124) and fz(x, y) > -28 else None)(q.uniform(-900, 900), q.uniform(-330, 420)), ("pino", "fronda", "pino"), fz, (1, 1.9), 4); bosque(700, lambda q: (lambda x, y: (x, y) if fz(x, y) > -20 else None)(q.uniform(-2600, 2600), q.uniform(1500, 3600)), ("pino",), fz, (5, 8), 6)
    gente(110, rect(-190, 190, -110, -58), sem=4, z=lambda x, y: .2, tocados=.1)
    graba("yacatas", [(-190, -170, 52), (-150, -170, 43), (-105, -162, 34)], [(-40, 0, 2), (-32, 0, 3), (-24, 0, 5)], [42, 41, 40], 4, {"a": ["base"], "b": ["base", "yac"]})


def mitla():
    limpia(); cielo(40, 212, nubes=.45, cenit="#4F82B0", horizonte="#EADFC6", sol=4.6); r = random.Random(15); f = cerros(420, 260, 480, 8); rejilla(4200, 380, f, suelo("#9A8454", "#7C7640", "#B49E6A", .7)); m = piedra("#C4AE88", "#A8926E", "#7C6A4C", 1.6, .8, .03); e = estuco("#D8C6A0", "#A8946E", .5, .5); rj = estuco("#94382A", "#66261A", .5, .5); p = estuco("#C9B68E", "#94835F", .7, .2); fon = estuco("#8A4232", "#5E2C22", .6, 1); mos = estuco("#DCCBA6", "#B8A47C", .3, 1)
    o = Obra(); o.caja(0, 0, 0, 60, 60, .3, p)
    # greca escalonada: módulo de 7x6 celdas repetido en mosaico de piedra
    G = ["1111111", "1000001", "1011101", "1010001", "1011111", "1000000", "1111111"]; R1 = ["1000000", "1100001", "1110011", "1111111", "0111100", "0011000", "0001000"]; R2 = ["1110111", "1000100", "1011101", "1010001", "1110111", "0100010", "1101110"]
    def panel(x, y, z, w, h, eje, pat, cel=.2):
        """tablero de mosaico remetido, con marco"""
        sx, sy = eje; g = math.atan2(sy, sx); nx, ny = sy, -sx; o.caja(x - nx * .02, y - ny * .02, z, w, .1, h, fon, g=g); nc = int((w - .24) / cel); nf = len(pat); cz_ = (h - .2) / nf
        for i in range(nc):
            for j in range(nf):
                if pat[j][i % len(pat[0])] == "1": u = -w / 2 + .12 + (i + .5) * (w - .24) / nc; o.caja(x + sx * u + nx * .09, y + sy * u + ny * .09, z + h - .1 - (j + 1) * cz_, (w - .24) / nc * .94, .16, cz_ * .94, mos, g=g)
    def palacio(cx, cy, g, w=38, d=9):
        c, s = math.cos(g), math.sin(g); L = lambda u, v: (cx + c * u - s * v, cy + s * u + c * v)
        def B(u, v, z, a, b, h, mt, a2=None, b2=None): x, y = L(u, v); o.tronco(x, y, z, a, b, h, mt, a2, b2, g=g)
        B(0, 0, .3, w + 5, d + 6, 1.7, m, w + 4, d + 5); B(0, 0, 2, w, d, 4.6, m); B(0, 0, 6.6, w + .5, d + .5, .7, e); B(0, 0, 7.3, w + .1, d + .1, .3, rj)
        x, y = L(0, -d / 2 - 2.4); o.escalera(x, y, .3, 13, 3.6, 1.7, m, g=g, n=7)
        for q in (-1, 0, 1): B(q * 4.2, -d / 2 - .02, 2, 2.2, .3, 2.6, liso("#160E09")); 
        for q in (-1.5, -.5, .5, 1.5): B(q * 4.2, -d / 2 - .1, 2, 1.7, .6, 2.6, m)
        B(0, -d / 2 - .12, 4.6, 16, .7, .75, m)
        for fila, (zz, hh) in enumerate(((2.35, 1.15), (3.75, 1.15), (5.2, 1.15))):
            for q in (-1, 1):
                for k, (u, ww) in enumerate(((10.2, 4.0), (15.2, 5.4)) if fila < 2 else ((10.2, 4.0), (15.2, 5.4))):
                    x, y = L(q * u, -d / 2 - .06); panel(x, y, zz, ww, hh, (c, s), (G, R1, R2)[(fila + k) % 3])
            if fila == 2:
                for u in (-5.4, 0, 5.4): x, y = L(u, -d / 2 - .06); panel(x, y, zz + .15, 5, hh, (c, s), R1 if u else G)
        for zz in (3.52, 4.92, 6.4): B(0, -d / 2 - .1, zz, w + .1, .34, .2, e)
    palacio(0, 21, 0); palacio(-24, 0, -pi / 2 + pi, 32, 8); palacio(24, 0, -pi / 2, 32, 8)
    for q in range(6): o.cil(-11 + q * 4.4, 34, 2, .55, 4.4, m, .45, 18)
    for k in range(90):
        a = r.random() * 6.3; d = r.uniform(75, 330); x, y = d * math.cos(a), d * math.sin(a) + 20
        if y < -30 and abs(x) < 40: continue
        choza(o, x, y, r.random() * 3, 6, 4.2)
    for x, y in ((-70, 60), (70, 70), (0, 90)): o.tronco(x, y, 0, 30, 30, 7, m, 22, 22); o.caja(x, y, 7, 10, 10, 4, e)
    o.cierra(); bosque(420, anillo(70, 520, 0, 30), ("organo", "nopal", "seco", "maguey", "fronda"), f, (.9, 1.7), 4); gente(26, rect(-15, 15, -12, 11), sem=9, tocados=.2, z=lambda x, y: .3)
    graba("mitla", [(-15, -19, 9.5), (-9, -14, 7), (-1, -8, 5.2)], [(2, 18, 3.6), (4, 17, 3.8), (7, 17, 4.0)], [44, 43, 42], 5)


def cabeza():
    """escaneo de una cabeza colosal en espacio de museo (rmark, CC BY 4.0)"""
    limpia(); cielo(0, 0, nubes=0, sol=0, fuerza=.004, cenit="#1A2430", horizonte="#0A0C10"); o = Obra(); o.caja(0, 0, -.5, 60, 60, .5, estuco("#3A3430", "#24201E", .5, .5, .55)); o.cil(0, 0, 0, 1.9, .35, estuco("#2E2A27", "#1E1B19", .4, 1, .6), n=70); o.cierra()
    cabeza_glb(GLB / "olmec_big2.glb", 0, 0, .35, 2.7, 0)
    foco((-4, -4, 6), (0, 0, 1.6), 620, "#FFD9A8", 1.2); foco((5, 1.5, 3.5), (0, 0, 1.6), 260, "#9FC4E8", 1.2); foco((0, 5, 5), (0, 0, 2), 320, "#FFE9C8", 1)
    graba("cabeza", [(-4.6, -6.2, 1.4), (-1.6, -7.2, 1.7), (2.2, -6.8, 2.1)], [(0, 0, 1.55), (0, 0, 1.6), (.2, 0, 1.6)], [36, 35, 34], 13, spp=20)


def sierra_cuenca(X, Y):
    """relieve de la Cuenca de México: sierras alrededor y los dos volcanes al sureste, con distancias comprimidas"""
    r = np.hypot(X, Y); k = np.clip((r - 5200) / 3600, 0, 1); b = k * 1250 * np.maximum(ruido2(X / 2300 + 3, Y / 2300 + 8, 6) - .12, 0)
    v = 2500 * np.exp(-(np.hypot(X - 9800, Y + 7000) / 1500) ** 1.15) + 2100 * np.exp(-((np.hypot((X - 11500) / 1.0, (Y + 1500) / 2.0)) / 1500) ** 1.3)
    v = v * (1 + .22 * (ruido2(X / 420 + 7, Y / 420, 5) - .5)); return np.maximum(b, v) - 6 * (1 - k) + np.maximum(0, ruido2(X / 700, Y / 700, 4) - .5) * 60 * k


def nieve(c="#6E7450", c2="#4C5838", z=1500):
    m = Mat("sierra"); g = m.nodo("ShaderNodeSeparateXYZ"); m.une(m.pos(), g.inputs[0]); a = m.nodo("ShaderNodeMath", {1: 900.}, operation="MULTIPLY_ADD"); m.une(m.ruido(.0016, 7), a.inputs[0]); m.une(g.outputs[2], a.inputs[2]); mr = m.nodo("ShaderNodeMapRange", {1: z + 450., 2: z + 700., 3: 0., 4: 1.}); m.une(a.outputs[0], mr.inputs[0])
    k = m.rampa(m.ruido(.0012, 8), [(.35, c2), (.62, c), (.8, "#8C8058")]); return m.color(m.mezcla(k, "#F2F1EC", mr.outputs[0])).relieve(m.ruido(.01, 8), .6, 14).pon(rug=1).m


def recinto(o, x0=0, y0=0, z0=1.2):
    """Recinto sagrado y Templo Mayor, según la planta arqueológica en términos generales"""
    m = piedra("#A6947A", "#8A7862", "#665842", 1.4, .6, .05); e = estuco("#E2D7BF", "#B0A284", .4, .4); rj = estuco("#9A3526", "#66241A", .45, .5); az = estuco("#3F6F8C", "#2C4C60", .4, .5); p = estuco("#D3C7A8", "#A09372", .7, .15)
    o.caja(x0, y0, z0, 340, 340, 1, p)
    for s in (-1, 1): o.caja(x0 + s * 170, y0, z0, 14, 354, 4.5, e); o.caja(x0, y0 + s * 170, z0, 326, 13.6, 4.6, e)
    # Templo Mayor, mira al poniente, dos adoratorios
    x, y = x0 + 70, y0; z = z0 + 1
    for k in range(4):
        a, b = 78 - k * 11, 84 - k * 10; h = 7.4; o.tronco(x, y, z, a, b, h, m, a - 3.2, b - 3.2); o.caja(x, y, z + h - .7, a - 3, b - 3, .8, e)
        for q in (-1, 1): o.escalera(x - (a - 3.2) / 2, y + q * 11.5, z, 15, 5.6 + (0 if k == 0 else 1.6), h, e, g=-pi / 2, alfarda=e, wa=1.6)
        z += h
    for q, c1, c2 in ((1, az, "agua"), (-1, rj, "guerra")):
        o.caja(x + 4, y + q * 11.5, z, 17, 15, 7, e); o.caja(x + 4, y + q * 11.5, z + 1.6, 17.4, 15.4, 1.2, c1); o.tronco(x + 4, y + q * 11.5, z + 7, 17.6, 15.6, 9, c1, 14, 11); o.caja(x + 4, y + q * 11.5, z + 16, 14.6, 11.6, 1.2, e)
        o.caja(x - 4.6, y + q * 11.5, z, .5, 4.4, 4.6, liso("#1C110C"))
        for k in range(6): o.caja(x + 4, y + q * 11.5 - 5 + k * 2, z + 17.2, 1.2, .9, 1.9, e)
    # Templo de Ehécatl, circular, frente al Templo Mayor
    o.cil(x0 - 40, y0, z0 + 1, 17, 5, m, 16, 48); o.cil(x0 - 40, y0, z0 + 6, 12, 5, m, 11.4, 48); o.cil(x0 - 40, y0, z0 + 11, 7.5, 5, e, 7.5, 40); o.giro(x0 - 40, y0, z0 + 16, [(8.6, 0), (5, 7), (.1, 12)], paja("#8E7A50", "#4E4028"), 32); o.escalera(x0 - 40 + 11, y0, z0 + 1, 10, 12, 10, e, g=pi / 2, alfarda=e)
    for (xx, yy, a, b, h, g) in ((x0 + 60, y0 + 100, 46, 40, 14, -pi / 2), (x0 + 60, y0 - 100, 46, 40, 14, -pi / 2), (x0 - 40, y0 + 95, 34, 34, 11, -pi / 2), (x0 - 40, y0 - 95, 34, 34, 11, -pi / 2), (x0 - 120, y0 + 60, 26, 40, 7, -pi / 2), (x0 - 120, y0 - 60, 26, 40, 7, -pi / 2)):
        n = max(2, int(h / 4.5)); hh = h / n
        for k in range(n): o.tronco(xx, yy, z0 + 1 + k * hh, a - k * 6, b - k * 6, hh, m, a - k * 6 - 2, b - k * 6 - 2); o.caja(xx, yy, z0 + 1 + (k + 1) * hh - .5, a - k * 6 - 1.9, b - k * 6 - 1.9, .6, rj)
        o.escalera(xx - a / 2 + n * 2.6, yy, z0 + 1, b * .3, n * 2.6 + 3, h, e, g=g, alfarda=e); t = a - n * 6; o.caja(xx + 2, yy, z0 + 1 + h, t * .5, t * .6, 4.6, e); o.tronco(xx + 2, yy, z0 + h + 5.6, t * .54, t * .64, 3.4, rj, t * .4, t * .5)
    for s in (-1, 1): o.tronco(x0 - 90, y0 + s * 6.5, z0 + 1, 56, 7, 4, m, 55, 5.6)
    o.caja(x0 - 40 + 46, y0 + 34, z0 + 1, 12, 5, 2.2, e)


def tenochtitlan():
    limpia(); cielo(21, 262, nubes=.6, cenit="#4C7C9E", horizonte="#F0D3A2", sol=4.8, color_sol="#FFD9A6"); r = random.Random(21)
    rejilla(34000, 620, sierra_cuenca, nieve()); rejilla(26000, 2, lambda X, Y: X * 0, agua("#2F6068", .09, .25))
    o = Obra(); e = [estuco("#E0D6BE", "#AFA182", .5, .5), estuco("#D2C5A6", "#9C8E6E", .6, .5), estuco("#C08A68", "#8A5C44", .6, .5), estuco("#B9A27C", "#86714F", .6, .5)]; tz = estuco("#C9BC9C", "#9A8B69", .7, .3); tier = suelo("#8A7A50", "#6E7038", "#A08C5C", 1)
    dentro = lambda x, y: (abs(x) / 1420) ** 3 + (abs(y - 120) / 1720) ** 3 < 1
    recinto(o)
    ej = [(0, -1), (0, 1), (-1, 0)]
    calz = lambda x, y: (abs(x) < 16 and (y < -160 or y > 160)) or (abs(y) < 16 and x < -160) or (abs(y) < 13 and x > 160)
    for a, b, c, d in ((0, -4200, 26, 8100), (0, 4600, 26, 8900), (-3900, 0, 7500, 24)): o.caja(a, b, .2, c, d, 1.6, tz)
    # islas de barrio separadas por canales; al borde, chinampas
    paso = 62
    for i in range(-23, 24):
        for j in range(-27, 31):
            x, y = i * paso, j * paso
            if not dentro(x, y) or (abs(x) < 200 and abs(y) < 200): continue
            borde = not dentro(x * 1.22, (y - 120) * 1.2 + 120)
            if abs(x) < 40 or abs(y) < 40:
                pass
            if borde:
                for k in range(4):
                    if r.random() < .9: o.caja(x, y - 23 + k * 15, .1, 52, 9.5, .7, tier)
                if r.random() < .5: o.caja(x + 14, y - 23, .8, 7, 6, 3, e[3]); o.techo(x + 14, y - 23, 3.8, 7, 6, 3, paja())
                continue
            o.caja(x, y, .1, paso - 8, paso - 8, 1.0, tz if r.random() < .5 else tier)
            if (abs(x) < 24) or (abs(y) < 24):
                for (dx, dy) in ((22, 18), (22, -18), (-22, 18), (-22, -18)) if abs(x) < 24 and abs(y) > 24 else ((18, 22), (-18, 22), (18, -22), (-18, -22)): o.caja(x + dx * (1.0 if abs(x) < 24 else 1), y + dy, 1.1, 9, 12, r.uniform(3, 6), r.choice(e))
                continue
            if r.random() < .05:  # templo de barrio
                h = r.uniform(7, 12); o.tronco(x, y, 1, 30, 30, h * .5, e[0], 25, 25); o.tronco(x, y, 1 + h * .5, 20, 20, h * .5, e[0], 15, 15); o.caja(x, y, 1 + h, 8, 9, 4, e[2]); o.tronco(x, y, 5 + h, 8.6, 9.6, 3, e[2], 6, 7); o.escalera(x - 10, y, 1, 8, 6, h, e[0], g=-pi / 2); continue
            for dx in (-16, 0, 16):
                for dy in (-16, 0, 16):
                    if (dx, dy) == (0, 0) or r.random() < .2: continue
                    a, b = r.uniform(11, 15), r.uniform(11, 15); o.caja(x + dx, y + dy, 1, a, b, r.uniform(3, 4.6) if r.random() < .85 else 7.4, r.choice(e))
    # palacios junto al recinto y Tlatelolco al norte
    for x, y, a, b in ((-250, -120, 120, 130), (-250, 120, 120, 120), (190 + 60, -140, 110, 120)):
        o.caja(x, y, 1, a, b, 1.4, tz)
        for k in range(12): t = k / 12 * 2 * pi; o.caja(x + math.cos(t) * a * .38, y + math.sin(t) * b * .38, 2.4, a * .2, b * .2, 6.5, e[0])
    recinto(o, 60, 1450, 1.2) if False else None
    o.caja(40, 1430, 1, 230, 210, 1, tz)
    for k in range(4): o.tronco(90, 1430, 2 + k * 6, 60 - k * 10, 64 - k * 10, 6, e[0], 57 - k * 10, 61 - k * 10)
    for q in (-1, 1): o.tronco(96, 1430 + q * 8, 26, 10, 11, 11, e[2], 8, 8)
    # acueducto de Chapultepec y dique de Nezahualcóyotl
    o.caja(-3000, 60, 1, 5000, 3, 2.2, e[0]); o.caja(2700, 600, -.5, 18, 9800, 2.0, tz)
    for x, y in ((-5600, 0), (0, 5200), (0, -5600), (-5200, 2600), (-4800, -3500), (4900, 3500), (5200, -2400)):
        for k in range(60): q = r.random() * 6.3; d = r.uniform(0, 480); o.caja(x + d * math.cos(q), y + d * math.sin(q), -1, 34, 34, r.uniform(5, 9), r.choice(e))
        o.tronco(x, y, 0, 70, 70, 24, e[0], 34, 34)
    o.cierra()
    def verde(q):
        x, y = q.uniform(-1400, 1400), q.uniform(-1550, 1800)
        if not dentro(x, y) or (abs(x) < 205 and abs(y) < 205): return None
        return (x, y) if not dentro(x * 1.22, (y - 120) * 1.2 + 120) or q.random() < .16 else None
    bosque(2600, verde, ("cipres", "fronda", "cipres"), lambda x, y: .6, (.8, 1.7), 5)
    # canoas
    o = Obra(); c = madera("#5A3E24", "#2E1D10")
    for k in range(170):
        x, y = r.uniform(-2600, 2600), r.uniform(-2600, 2900)
        if dentro(x * .98, y): x = round(x / paso) * paso + paso / 2; 
        g = r.random() * 3; o.tronco(x, y, .05, 6.5, 1.3, .7, c, 8.6, 1.7, g=g)
    o.cierra(); gente(260, rect(-150, 28, -150, 150, ((-40, 0, 44, 44), (-40, 95, 40, 40), (-40, -95, 40, 40), (-90, 0, 60, 24))), sem=7, z=lambda x, y: 2.2, tocados=.15); gente(80, rect(-11, 11, -1200, -180), sem=9, z=lambda x, y: 1.8)
    graba("tenochtitlan", [(-3100, 2500, 1350), (-2350, 1750, 980), (-1500, 1050, 600)], [(500, -650, 0), (380, -480, 0), (230, -230, 0)], [44, 44, 43], 6)
    graba("templo_mayor", [(-150, -96, 34), (-128, -70, 32), (-104, -40, 30)], [(62, 4, 24), (64, 3, 25), (66, 2, 27)], [44, 43, 42], 4)


def chinampas():
    limpia(); cielo(24, 118, nubes=.6, cenit="#5488A8", horizonte="#F0DBB2", sol=4.4, color_sol="#FFE0B2"); r = random.Random(23)
    rejilla(34000, 420, lambda X, Y: np.where(np.hypot(X, Y) < 3000, -5, sierra_cuenca(X * 1.2, Y * 1.2) * .7), nieve()); rejilla(9000, 2, lambda X, Y: X * 0, agua("#36584A", .14, .6)); t = suelo("#5A4630", "#4A3A26", "#6E5638", 6); o = Obra(); ma = madera(); fila = []
    for i in range(-4, 5):
        for j in range(0, 9):
            x, y = i * 12.5, -6 + j * 34; o.tronco(x, y + 14, -.8, 9.2, 30, 1.45, t, 8.4, 29.2)
            for k in range(15):
                for s in (-1, 1): o.tubo((x + s * 4.5, y + k * 2.05, -.8), (x + s * 4.4, y + k * 2.05, .75), .06, ma)
            fila.append((x, y))
            # surcos y cultivos
            tp = r.choice(["maiz", "maiz", "bajo", "flor", "maiz"])
            for u in range(6):
                for v in range(17):
                    px, py = x - 3.4 + u * 1.36, y + .6 + v * 1.65
                    if tp == "maiz": pon(arbol("maiz", r.randrange(5)), px, py, .6, r.uniform(.75, 1.1), r.random() * 6)
                    else:
                        pon(arbol("hortaliza", r.randrange(4)), px, py, .6, r.uniform(1.2, 1.9), r.random() * 6)
                        if tp == "flor": [o.esfera(px + r.uniform(-.25, .25), py + r.uniform(-.25, .25), 1.05 + r.uniform(0, .15), .09, liso(r.choice(["#C2662E", "#C99A35"]), .9), 1, 1, .7, 7, 5) for _ in range(3)]
            for v in range(5):
                if r.random() < .8: pon(arbol("cipres", r.randrange(5)), x + 4.3, y + 2 + v * 6.2, .5, r.uniform(.8, 1.15), r.random() * 6)
    for x, y, g in ((-6.25, 3, pi / 2), (6.2, 22, pi / 2 + .05), (-6.3, 46, pi / 2), (18.7, 14, pi / 2), (6.2, 66, pi / 2)):
        c = madera("#5A3E24", "#2E1D10"); o.tronco(x, y, -.15, 5.4, .8, .5, c, 6.6, 1.25, g=g); o.tronco(x, y, .3, 4.8, .8, .08, liso("#1C120B"), g=g); pon(figura(r.choice(TELAS), "pie", sem=2), x, y + 2, .2, 1, pi); o.tubo((x + .35, y + 2.2, -1), (x + .1, y + 1.9, 2.8), .035, ma)
        for k in range(5): o.esfera(x + r.uniform(-.25, .25), y - 1.6 + k * .5, .55, .27, liso(r.choice(["#C2662E", "#7E9240", "#C99A35"]), .8), n=9, m=6)
    choza(o, 0, 30, 0, 5, 4) if False else None; o.cierra(); gente(16, lambda q: (lambda f: (f[0] + q.uniform(-3, 3), f[1] + q.uniform(1, 26)))(q.choice(fila[:40])), sem=5, z=lambda x, y: .62)
    graba("chinampas", [(-3.5, -34, 15), (0, -31, 11.5), (5, -27, 8.5)], [(0, 40, -2), (0, 38, 0), (-1, 36, 1)], [46, 45, 44], 5)


def mercado():
    """tianguis de Tlatelolco: calles de puestos ordenadas por mercancía"""
    limpia(); cielo(46, 160, nubes=.5, cenit="#4F82AC", horizonte="#EBDDBE", sol=4.4); r = random.Random(24); o = Obra(); p = estuco("#CDBE98", "#9C8C66", .7, .3); e = estuco("#E0D6BE", "#AFA182", .5, .5); rj = estuco("#9A3526", "#66241A", .45, .5); m = piedra("#A6947A", "#8A7862", "#665842", 1.4, .6, .05)
    rejilla(900, 60, lambda X, Y: X * 0 - .02, p); rejilla(34000, 420, lambda X, Y: np.where(np.hypot(X, Y) < 3000, -5, sierra_cuenca(X, Y)), nieve())
    for k in range(4): o.tronco(18, 118, k * 6.5, 62 - k * 10, 60 - k * 10, 6.5, m, 58 - k * 10, 56 - k * 10); o.caja(18, 118, (k + 1) * 6.5 - .6, 58.4 - k * 10, 56.4 - k * 10, .7, rj); 
    for k in range(4):
        for q in (-1, 1): o.escalera(18 + q * 6, 118 - (56 - k * 10) / 2, k * 6.5, 9, 4.5, 6.5, e, alfarda=e, wa=.9)
    for q, c in ((-1, estuco("#3F6F8C", "#2C4C60", .4, .5)), (1, rj)): o.caja(18 + q * 6, 121, 26, 10, 11, 5, e); o.tronco(18 + q * 6, 121, 31, 10.6, 11.6, 6, c, 8, 8)
    for s in (-1, 1):  # portales
        o.caja(s * 52, 40, 0, 12, 160, .8, e); o.caja(s * 56, 40, .8, 4, 160, 4.4, e); o.caja(s * 52, 40, 4.6, 13, 160, .8, rj)
        for k in range(32): o.caja(s * 47, -38 + k * 5, .8, .8, .8, 3.9, e)
    o.caja(0, 78, 0, 100, 9, .8, e); telas = [estuco(c, c2, .4, 3) for c, c2 in (("#E3D8BC", "#B5A680"), ("#D8C49A", "#A48C5E"), ("#A8664E", "#7E4430"), ("#C2A878", "#94784A"), ("#9AA590", "#6E7E6A"))]
    ma = madera("#6A4A2C", "#3A2616"); bar = [liso(c, .7, var=.4) for c in ("#A6522C", "#7E3A22", "#C08A55", "#4A3224")]; fru = [liso(c, .7, var=.2) for c in ("#C2402A", "#C9832E", "#6E8C34", "#D2B04A", "#7A2E3A", "#E0D3AE")]; ces = paja("#B79A5C", "#7A6234", 3)
    for i in range(-5, 6):
        for j in range(-3, 17):
            x, y = i * 7.4, j * 4.3
            if abs(i) == 0 or r.random() < .08: continue
            tp = (i * 3 + j // 5) % 4; h = 2.5; g = r.uniform(-.05, .05)
            for sx in (-1, 1):
                for sy in (-1, 1): o.tubo((x + sx * 1.6, y + sy * 1.25, 0), (x + sx * 1.6, y + sy * 1.25, h + (.35 if sy > 0 else 0)), .045, ma, n=6)
            t = r.choice(telas); vs = []; 
            for a in range(7):
                for b in range(4): u, v = a / 6, b / 3; vs.append((x - 2 + 4 * u, y - 1.6 + 3.2 * v, h + .35 * v - .28 * math.sin(pi * u) * math.sin(pi * v) + .02 * r.random()))
            o.malla(vs, [(a * 4 + b, a * 4 + 4 + b, a * 4 + 5 + b, a * 4 + 1 + b) for a in range(6) for b in range(3)], t, True); o.caja(x, y - .3, 0, 3.2, 2.2, .06, ces)
            for k in range(13):
                px, py = x + r.uniform(-1.4, 1.4), y + r.uniform(-1.25, .5)
                if tp == 0: s = r.uniform(.7, 1.3); o.giro(px, py, .06, [(.1 * s, 0), (.24 * s, .14 * s), (.25 * s, .3 * s), (.13 * s, .44 * s), (.17 * s, .5 * s)], r.choice(bar), 12)
                elif tp == 1:
                    o.giro(px, py, .06, [(.22, 0), (.33, .22)], ces, 12); f = r.choice(fru)
                    for q in range(6): o.esfera(px + r.uniform(-.17, .17), py + r.uniform(-.17, .17), .27, .09, f, n=7, m=5)
                elif tp == 2: o.caja(px, py, .06, .6, .42, r.uniform(.12, .4), r.choice(telas), g=r.random())
                else: o.giro(px, py, .06, [(.27, 0), (.32, .2), (.2, .34), (.01, .46)], r.choice(fru), 12)
            pon(figura(r.choice(TELAS), "sienta", sem=r.randrange(4)), x + r.uniform(-.8, .8), y + .95, .06, 1, r.uniform(-.3, .3))
    o.cierra(); gente(330, lambda q: (lambda i, y: (i * 7.4 + 3.7 + q.uniform(-1.2, 1.2), y))(q.randrange(-6, 6), q.uniform(-14, 72)), sem=6, tocados=.05); gente(70, rect(-2.8, 2.8, -4, 74), sem=8, tocados=.06)
    graba("mercado", [(-7, -26, 12), (-3.5, -23, 9.5), (.8, -19, 7.5)], [(4, 40, 2), (4, 40, 3), (5, 42, 4.4)], [46, 45, 44], 5)


if __name__ == "__main__":
    for e in sys.argv[1:]: globals()[e]()
