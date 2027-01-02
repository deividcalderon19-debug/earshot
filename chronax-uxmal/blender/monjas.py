"""Cuadrángulo de las Monjas. Toma a: descenso al patio. Toma b: la greca se desarma y vuelve a ensamblarse.

Planta: calco del plano de HJPD (Uxmal Plan2.jpg, CC BY 3.0), 0,158 m por píxel del recorte.
Alturas y número de puertas: Stephens (1843) y fotografías. Los motivos del friso son simplificaciones de los documentados
en cada edificio; su secuencia exacta es una reconstrucción interpretativa.
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comun import *
import ornamento as O
import adivino as A

K = .158; C0 = (395, 425)                                    # centro del patio en el recorte
pl = lambda x, y: ((x - C0[0]) * K, (C0[1] - y) * K)


def fachada(B, N_, p0, p1, z, H, fondo, puertas, estilo, ancho_puerta=1.7, atras=False, arco=None):
    """Edificio con fachada de p0 a p1 (vista desde el patio, de izquierda a derecha)."""
    (xa, ya), (xb, yb) = p0, p1; L = math.hypot(xb - xa, yb - ya); M = Matrix.Translation((xa, ya, z)) @ Matrix.Rotation(math.atan2(yb - ya, xb - xa), 4, "Z")
    S, T = B["sillar"], B["talla"]; zm = H * .47; dz = .72; zf = zm + dz; zc = H - .66; hf = zc - zf
    tramos = [(0, L)] if arco is None else [(0, arco - 1.9), (arco + 1.9, L)]
    for a, b in tramos: S.caja(a, b, 0, fondo, 0, H, M=M)
    B['estuco'].caja(.15, L - .15, .15, fondo - .15, H - .2, H + .06, M=M)                 # azotea estucada
    if arco is not None:                                        # arco de ingreso del edificio sur
        for s in (-1, 1): S.prisma([(arco + s * 1.9, 2.9), (arco + s * 1.9, H), (arco, H), (arco, H - .35), (arco + s * .2, H - .5)], 0, fondo, M)
    def franja(f):
        for a, b in tramos: f(a, b)
    franja(lambda a, b: O.moldura(T, a - .05, b + .05, 0, M, .42, sal=.14)); franja(lambda a, b: O.moldura(T, a - .1, b + .1, zm, M, 1.0)); O.moldura(T, -.1, L + .1, zc, M, .92, sal=.36)
    sep = L / len(puertas) if not hasattr(puertas[0], "__len__") else 0
    for c in puertas:
        N_.caja(c - ancho_puerta / 2, c + ancho_puerta / 2, -.03, .2, .3, zm - .32, M=M)
        for s in (-1, 1): S.caja(*sorted((c + s * ancho_puerta / 2, c + s * (ancho_puerta / 2 + .34))), -.05, .1, .3, zm, .01, M)
        S.caja(c - ancho_puerta / 2 - .34, c + ancho_puerta / 2 + .34, -.05, .1, zm - .32, zm, .01, M)
    med = [(a + b) / 2 for a, b in zip(puertas[:-1], puertas[1:])]
    if arco is not None: med = [m for m in med if abs(m - arco) > 3]
    zmed = zf + hf / 2
    if estilo == "sur":
        for c in puertas: O.choza(T, c, zf + .05, min(1.0, hf / 1.75), M)
        for a, b in zip([0] + med, med + [L]):
            for u, v in ((a + .7, (a + b) / 2 - 1.5), ((a + b) / 2 + 1.5, b - .7)):
                if v - u > .5 and not (arco and abs((u + v) / 2 - arco) < 2.4): O.celosia(T, u, v, zf, zc, M, .5)
        for m in med + [.35, L - .35]: O.columnillas(T, m - .62, m + .62, zf, zc, M, .14)
    elif estilo == "este":
        cab = [p for p in puertas]; c0 = puertas[len(puertas) // 2]
        O.celosia(T, 1.9, c0 - 1.1, zf, zc, M, .5); O.celosia(T, c0 + 1.1, L - 1.9, zf, zc, M, .5)
        for c in med + [L * .075 + 1, L - L * .075 - 1]:         # barras de serpientes bicéfalas en V
            for i in range(8):
                w = (.75 + i * .21); zz = zf + .1 + i * (hf - .2) / 8; T.caja(c - w, c + w, -.30, .0, zz, zz + (hf - .2) / 8 * .62, .02, M)
                for s in (-1, 1): T.caja(*sorted((c + s * w, c + s * (w + .22))), -.36, .0, zz - .03, zz + (hf - .2) / 8 * .75, .03, M)
            T.caja(c - .22, c + .22, -.42, .0, zf + hf * .62, zf + hf * .9, .05, M)
        for c in (.95, c0, L - .95):
            for k in range(3): O.mascaron(T, c, zf + hf * (k + .5) / 3, hf / 3 / 1.02, M)
    elif estilo == "norte":
        for i, c in enumerate(puertas):
            if i % 2 == 1:
                n = 4; h = (H + 1.9 - zf) / n; S.caja(c - 1.15, c + 1.15, -.12, 1.4, H - .1, H + 1.9, M=M)
                for k in range(n): O.mascaron(T, c, zf + h * (k + .5), h / 1.02, M, y=-.1)
            else: O.choza(T, c, zf + .05, min(1.0, hf / 1.75), M)
        for i, m in enumerate(med):
            d = med[1] - med[0] if len(med) > 1 else 6; q = d / 2 - 1.25; O.celosia(T, m - q, m + q, zf, zc, M, .5, sal=.12); g = min(hf - .15, 2 * q * .48)
            O.greca(T, m - g - .05, zf + .08, g, hf - .15, .24, True, M, piezas=False); O.greca(T, m + .05, zf + .08, g, hf - .15, .24, False, M, piezas=False)
        for m in (.5, L - .5): O.columnillas(T, m - .4, m + .4, zf, zc, M, .14)
    elif estilo == "oeste":
        O.celosia(T, 1.9, L - 1.9, zf, zc, M, .5, sal=.10)
        for i, m in enumerate(med):
            g = hf * .96; O.greca(T, m - g - .1, zf + .04, g, g, .28, i < len(med) / 2, M, piezas=False); O.greca(T, m + .1, zf + .04, g, g, .28, i >= len(med) / 2, M, piezas=False)
        for i, c in enumerate(puertas):
            if i == len(puertas) // 2:                           # dosel con trono sobre la puerta central
                T.caja(c - 1.0, c + 1.0, -.5, 0, zf, zf + .35, .03, M); T.caja(c - 1.15, c + 1.15, -.55, 0, zf + hf * .62, zf + hf * .95, .05, M); O.columnillas(T, c - 1.0, c - .55, zf + .35, zf + hf * .62, M, .11); O.columnillas(T, c + .55, c + 1.0, zf + .35, zf + hf * .62, M, .11)
            elif i in (1, len(puertas) - 2): [O.mascaron(T, c, zf + hf * (k + .5) / 3, hf / 3 / 1.02, M) for k in range(3)]
            else: O.choza(T, c, zf + .05, min(1.0, hf / 1.75), M)
        for c in (.95, L - .95): [O.mascaron(T, c, zf + hf * (k + .5) / 3, hf / 3 / 1.02, M) for k in range(3)]
        for s in (0, 1):                                         # cuerpos de las serpientes emplumadas que recorren el friso
            xs = np.linspace(2.0, L - 2.0, 150); zs = zmed + (hf * .40) * np.sign(np.sin(xs / L * 9 * np.pi + s * np.pi)) * np.abs(np.sin(xs / L * 9 * np.pi + s * np.pi)) ** .6
            for (x0, z0), (x1, z1) in zip(zip(xs[:-1], zs[:-1]), zip(xs[1:], zs[1:])):
                R = M @ Matrix.Translation(((x0 + x1) / 2, -.34, (z0 + z1) / 2)) @ Matrix.Rotation(-math.atan2(z1 - z0, x1 - x0), 4, "Y"); w = math.hypot(x1 - x0, z1 - z0) / 2
                T.caja(-w * .94, w * .94, -.08, .10, -.14, .14, .03, R)
    if atras: O.moldura(T, -L - .1, .1, zm, M @ Matrix.Translation((0, fondo, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), 1.0); O.moldura(T, -L - .1, .1, zc, M @ Matrix.Translation((0, fondo, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), .92)
    return M, L


def plataforma(B, p0, p1, fondo, salida, z, n, ancho=None):
    """Basamento con escalones a lo largo del frente (o en el tramo `ancho`)."""
    (xa, ya), (xb, yb) = p0, p1; L = math.hypot(xb - xa, yb - ya); M = Matrix.Translation((xa, ya, 0)) @ Matrix.Rotation(math.atan2(yb - ya, xb - xa), 4, "Z")
    B["sillar"].caja(-2.5, L + 2.5, -salida, fondo + 2.5, -.3, z - .02, M=M); B["estuco"].caja(-2.5, L + 2.5, -salida, fondo + 2.5, z - .04, z, M=M)
    a, b = ancho or (-2.0, L + 2.0); h = z / n; d = .34 if z < 3 else .42
    for i in range(n): B["esc"].caja(a, b, -salida - (n - i) * d, -salida + .1, i * h - .02, (i + 1) * h, .02, M)


def cuadrangulo(m):
    B = {k: Bloques() for k in ("sillar", "talla", "esc", "estuco")}; N_ = Bloques()
    rep = lambda L, n, mg=0.0: [mg + (i + .5) * (L - 2 * mg) / n for i in range(n)]
    dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
    o0, o1 = pl(90, 508), pl(213, 207); plataforma(B, o0, o1, 10, 3.2, 1.9, 7); fachada(B, N_, o0, o1, 1.9, 6.7, 10, rep(dist(o0, o1), 7), "oeste")
    e0, e1 = pl(680, 348), pl(607, 627); plataforma(B, e0, e1, 10, 3.0, 1.9, 7); pe = rep(dist(e0, e1), 5); fachada(B, N_, e0, e1, 1.9, 6.7, 10, pe, "este", 1.8)
    n0, n1 = pl(247, 128), pl(745, 282); Ln = dist(n0, n1); plataforma(B, n0, n1, 7.6, 13, 5.8, 20, (Ln * .30, Ln * .69)); fachada(B, N_, n0, n1, 5.8, 7.4, 7.6, rep(Ln, 11), "norte")
    s0, s1 = pl(563, 622), pl(140, 512); Ls = dist(s0, s1); ps = [x for x in rep(Ls / 2 - 2.6, 4)]; ps = ps + [Ls - x for x in ps[::-1]]
    plataforma(B, s0, s1, 7.2, 2.0, .9, 3); fachada(B, N_, s0, s1, .9, 5.9, 7.2, ps, "sur", 1.6, True, Ls / 2)
    # fachada exterior sur: mismas puertas, hacia la gran plaza
    M = Matrix.Translation((*pl(128, 555), .9)) @ Matrix.Rotation(math.atan2(pl(552, 665)[1] - pl(128, 555)[1], pl(552, 665)[0] - pl(128, 555)[0]), 4, "Z")
    for c in ps:
        N_.caja(c - .8, c + .8, -.03, .2, .3, 2.45, M=M); O.choza(B["talla"], c, 3.55, .95, M)
    for a, b in zip([0] + [(x + y) / 2 for x, y in zip(ps[:-1], ps[1:])], [(x + y) / 2 for x, y in zip(ps[:-1], ps[1:])] + [Ls]):
        for u, v in ((a + .4, (a + b) / 2 - 1.3), ((a + b) / 2 + 1.3, b - .4)):
            if v - u > .5 and abs((u + v) / 2 - Ls / 2) > 2.6: O.celosia(B["talla"], u, v, 3.5, 5.25, M, .5)
    # templos bajos junto a la escalinata norte (el de la izquierda, llamado de Venus, con columnas)
    for (a, b), cols in (((pl(283, 230), pl(378, 259)), 4), ((pl(553, 313), pl(614, 332)), 2)):
        L = dist(a, b); M = Matrix.Translation((*a, 0)) @ Matrix.Rotation(math.atan2(b[1] - a[1], b[0] - a[0]), 4, "Z"); B["sillar"].caja(0, L, .4, 6, 0, 4.4, M=M); B["sillar"].caja(0, L, 0, .5, 2.5, 4.4, M=M); N_.caja(.8, L - .8, .36, .42, .2, 2.5, M=M)
        B["sillar"].caja(0, .9, 0, .5, 0, 2.5, M=M); B["sillar"].caja(L - .9, L, 0, .5, 0, 2.5, M=M); O.moldura(B["talla"], 0, L, 2.5, M, .7); O.moldura(B["talla"], 0, L, 3.9, M, .7)
        for i in range(cols): B["talla"].cilindro((.9 + (i + 1) * (L - 1.8) / (cols + 1), .25), .30, 0, 2.5, 14, M=M)
    g = Bloques(); a = [pl(*q) for q in ((30, 180), (265, 60), (800, 225), (680, 660), (590, 720), (60, 575))]
    g.agrega([(x, y, 0) for x, y in a] + [(x, y, -1.3) for x, y in a], [(5, 4, 3, 2, 1, 0)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)]); g.objeto("Patio", m["estuco"])
    for k, b in B.items(): b.objeto("Monjas " + k, m[k])
    N_.objeto("Monjas vanos", m["neg"])


def toma_a(a):
    s = nueva(14); m = A.materiales(); m['esc'] = material('Escalones labrados', 'talla', 5, tinte=((.78, .78, .74), .9), relieve=.9, detalle=.5); cuadrangulo(m); antes = set(bpy.data.objects); A.piramide(m)
    pad = bpy.data.objects.new("Adivino", None); s.collection.objects.link(pad)
    for o in set(bpy.data.objects) - antes - {pad}: o.parent = pad
    pad.location = (*pl(1055, 742), -1.0); pad.rotation_euler[2] = -math.radians(15.5)
    T = Bloques(); T.caja(-9000, 9000, -9000, 9000, -2.4, -1.2); T.objeto("Terreno", m["hierba"]); horizonte(A.dosel(), 330, 3.0)
    S_ = Bloques(); S_.caja(-45, 62, -120, -30, -1.3, -1.12); S_.objeto("Plaza", m["estuco"])
    r = np.random.default_rng(8); P = r.uniform(-340, 340, (8600, 2)); x, y = P[:, 0], P[:, 1]
    libre = ((abs(x) < 74) & (y > -58) & (y < 76)) | ((x > 50) & (x < 150) & (abs(y + 48) < 52)) | ((abs(x - 6) < 52) & (y < -28) & (y > -150)); P = P[~libre]; selva(P, np.full(len(P), -1.3), r=(2.6, 5.0))
    cielo((43, 128), .8, 5.0, giro=200); cam = camara(25); n = 210
    fo = ((pl(90, 508)[0] + pl(213, 207)[0]) / 2, (pl(90, 508)[1] + pl(213, 207)[1]) / 2)
    def cuadro(i, t):
        P_ = trayecto([(0, (12, -122, 112)), (3.25, (5, -93, 97)), (4.7, (-3, -12, 16)), (5.6, (-15, 3, 6.6)), (7, (-23.5, 5.6, 5.2))], t)
        Q_ = trayecto([(0, (1, 2, 0)), (3.25, (0, 4, 0)), (4.7, (-24, 10, 4.2)), (5.6, (-34, 9.2, 5.4)), (7, (-37, 9.6, 5.9))], t); mira(cam, P_, Q_)
        cam.data.lens = trayecto([(0, 24.0), (3.5, 24.0), (5.8, 33.0), (7, 35.0)], t)
    marcas = lambda i, t: dict(norte=proyecta(cam, (2, 34, 15)), oeste=proyecta(cam, (fo[0], fo[1], 9.5)), este=proyecta(cam, (40, -10, 9.5)), sur=proyecta(cam, (-7, -23, 7.5)), adivino=proyecta(cam, (*pl(1055, 742), 31)))
    return "monjas_a", n, cuadro, marcas


def toma_b(a):
    """Panel del friso: greca, celosía y mascarón, sillar por sillar."""
    s = nueva(16); s.cycles.diffuse_bounces = 2; H = 2.5; m = dict(talla=material("Piedra tallada", "talla", 1.3, relieve=.8, bruma=False, detalle=.5), fondo=material("Núcleo", "roca", 2.2, tinte=((.62, .54, .44), .8), bruma=False), sillar=material("Sillar", "sillar", 2.6, bruma=False))
    w = Bloques(); w.caja(-6, 8, .10, .6, -3, H + .5); w.objeto("Núcleo del muro", m["fondo"])
    f = Bloques(); O.moldura(f, -6, 8, -.48, None, .62, sal=.26); O.moldura(f, -6, 8, H + .04, None, .95, sal=.40); f.caja(-6, 8, -.1, .6, H + .7, H + .95); f.caja(-6, 8, -.02, .1, -3, -.48); f.objeto("Molduras", m["talla"])
    sl = Bloques(); sl.caja(-6, 8, -.05, .1, -3, -.47); sl.objeto("Muro liso", m["sillar"])
    gre, cel, mas, gre2 = Piezas(), Piezas(), Piezas(), Piezas(); O.greca(gre, -1.25, 0, 2.5, H, .34, True, None, .34)
    O.greca(gre2, 4.95, 0, 2.5, H, .34, False, None, .34); O.celosia(cel, 1.32, 2.42, 0, H, None, .37, .16); O.columnillas(cel, 2.48, 3.10, 0, H, None, .088); [O.mascaron(mas, 3.98, H * (k + .5) / 3, .80, None) for k in range(3)]
    cel2 = Bloques(); O.celosia(cel2, -3.4, -1.3, 0, H, None, .42, .16); cel2.objeto("Celosía lateral", m["talla"]); gre2.objetos("Greca B", m["talla"])
    # relleno de celosía en los huecos de la greca
    hue = Bloques(); O.celosia(hue, -1.25, -.57, 0, H, None, .34, .10); hue.objeto("Relleno", m["talla"])
    r = np.random.default_rng(12); G = []
    for lista, t0, dt in ((gre.objetos("Greca", m["talla"]), 1.55, .052), (cel.objetos("Celosía", m["talla"]), 3.0, .022), (mas.objetos("Mascarón", m["talla"]), 3.5, .012)):
        for j, o in enumerate(lista):
            c = Vector(o.location); rad = Vector((c.x - 0, 0, c.z - H / 2)) * (.34 if lista[0].name.startswith("Greca") else .12); k = 1.0 if lista[0].name.startswith("Greca") else .75
            G.append((o, c, c + rad + Vector((r.normal(0, .10), -k * r.uniform(.7, 1.75), r.normal(0, .10))), Vector(r.normal(0, .32, 3)), t0 + j * dt, lista[0].name[:3]))
    s.world = None; sol = cielo((46, 148), .55, 4.6, (1, .90, .74), 1.2, giro=30); cam = camara(38); n = 210
    def cuadro(i, t):
        for o, c, e, g, t0, tipo in G:
            abre = suave5((t - .25 - .006 * (t0 - 1.5)) / 1.05) if tipo == "Gre" else 1.0
            u = abre * (1 - suave5((t - t0) / .75)); o.location = c.lerp(e, u); o.rotation_euler = g * u
        P = trayecto([(0, (-.5, -6.2, 1.0)), (1.6, (-.9, -6.9, 1.35)), (3.1, (.2, -6.2, 1.3)), (4.3, (1.9, -5.6, 1.2)), (5.6, (3.5, -5.0, 1.0)), (7, (3.75, -4.5, .95))], t)
        Q = trayecto([(0, (0, 0, 1.25)), (1.6, (0, 0, 1.22)), (3.1, (.3, 0, 1.22)), (4.3, (2.1, 0, 1.22)), (5.6, (3.9, 0, 1.22)), (7, (3.98, 0, 1.22))], t); mira(cam, P, Q)
    marcas = lambda i, t: dict(greca=proyecta(cam, (0, -.3, H)), celosia=proyecta(cam, (1.87, -.2, H)), columnillas=proyecta(cam, (2.79, -.2, H)), mascaron=proyecta(cam, (3.98, -.3, H)))
    return "monjas_b", n, cuadro, marcas


if __name__ == "__main__":
    a = argumentos(); toma, n, cuadro, marcas = {"a": toma_a, "b": toma_b}[a.toma](a)
    if a.guardar: cuadro(0, 0.0); guarda("cuadrangulo_monjas" if a.toma == "a" else "greca_puuc")
    else: rinde(toma, n, cuadro, a, marcas)
