"""Pirámide del Adivino. Toma a: vista general y planta ovalada. Toma b: cinco etapas en corte este-oeste.

Medidas: 69 × 49 m de base y perfil tomado del corte E-O de HJPD (Uxmal Adivino vert.jpg, CC BY-SA 3.0),
escala 0,0282 m/px; alturas contrastadas con Stephens (1843): 88 pies hasta la plataforma y 105 hasta el templo.
La extensión norte-sur de las etapas I-IV no está documentada en el corte: es hipotética.
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comun import *
import ornamento as O
from mathutils import Quaternion

E_ = .0282; X0 = 975; Z0 = 1103
px = lambda x, y: ((x - X0) * E_, (Z0 - y) * E_)          # píxel del corte -> metros (x, z)


def lofteado(nombre, niveles, mat, n=72, medio=False, esc_uv=6.0, p=2.5):
    """niveles: (z, x_oeste, x_este, semieje N-S). Superelipse; medio=True conserva solo la mitad norte."""
    a = np.linspace(0, np.pi, n // 2 + 1) if medio else np.linspace(0, 2 * np.pi, n, endpoint=False)
    f = lambda v: np.sign(v) * np.abs(v) ** (2 / p); V, uv = [], []
    s = 0; ant = None
    for z, xw, xe, L in niveles:
        x = (xw + xe) / 2 + (xe - xw) / 2 * f(np.cos(a)); y = L * f(np.sin(a))
        if ant is not None: s += np.hypot(z - ant[0], max(abs(xe - ant[2]), abs(L - ant[3])))
        ant = (z, xw, xe, L); V.append(np.c_[x, y, np.full(len(a), z)])
        d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; uv.append(np.c_[d / esc_uv, np.full(len(a), s / esc_uv)])
    m = len(a); V = np.concatenate(V); uv = np.concatenate(uv); C = []; k = len(niveles)
    for j in range(k - 1):
        for i in range(m - 1 if medio else m): C.append((j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i))
    C.append(tuple(range((k-1)*m, k*m)))
    if medio: C.append(tuple([j*m for j in range(k)] + [j*m+m-1 for j in range(k-1, -1, -1)]))
    o = malla(nombre, V, C, mat); me = o.data; ul = me.uv_layers.new(name="UV")
    for pol in me.polygons:
        vs = [me.loops[l].vertex_index for l in pol.loop_indices]
        for l, vi in zip(pol.loop_indices, vs):
            if len(vs) == 4 and pol.normal.z < .95:
                u = uv[vi].copy()
                if not medio and vi % m == 0 and max(v % m for v in vs) == m - 1: u[0] = uv[vi - vi % m + m - 1][0] + .2
            else: u = V[vi][:2] / esc_uv if pol.normal.z > .5 else V[vi][[0, 2]] / esc_uv
            ul.data[l].uv = u
    return o


def escalera(B, x_pie, z_pie, x_alto, z_alto, y0, y1, n):
    """Tramo recto en dirección X; macizo hasta el suelo por debajo."""
    dx, dz = (x_alto - x_pie) / n, (z_alto - z_pie) / n
    for i in range(n):
        xa, xb = x_pie + i * dx, x_alto + (.02 if dx > 0 else -.02)
        xa, xb = (xa, x_pie + (i + 2.6) * dx); e = .006 * (i % 4)      # retranqueo: dos caras en el mismo plano se sombrean entre sí
        B.caja(min(xa, xb), max(xa, xb), y0 + e, y1 - e, z_pie + i * dz - .6, z_pie + (i + 1) * dz, .02)
    B.prisma([(x_pie, z_pie), (x_alto, z_pie), (x_alto, z_alto - dz)], y0 + .05, y1 - .05)


def templo_iv(B, N_):
    """Fachada tipo Chenes: puerta como fauces abiertas, mascarones apilados en las esquinas."""
    xw = px(602, 0)[0]; z = 18.0; h = 7.2; w = 3.75
    M = Matrix.Translation((xw, 0, z)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    B["sillar"].caja(xw, -1.5, -w, -1.05, z, z + h); B["sillar"].caja(xw, -1.5, 1.05, w, z, z + h); B["sillar"].caja(xw, -1.5, -1.05, 1.05, z + 3.1, z + h)
    N_.caja(xw + .5, xw + 1.0, -1.05, 1.05, z, z + 3.1)
    T = B["talla"]
    for s in (-1, 1):
        for k in range(4): O.mascaron(T, s * (w - .85), .75 + k * 1.22, 1.05, M)
        for k in range(3): T.caja(s * 1.45 - .30, s * 1.45 + .30, -.34, .05, .1 + k * 1.05, 1.02 + k * 1.05, .03, M)
    O.mascaron(T, 0, 4.35, 2.1, M); O.mascaron(T, -1.15, 6.05, 1.1, M); O.mascaron(T, 1.15, 6.05, 1.1, M)
    for i in range(7): T.caja(-.98 + i * .29, -.98 + i * .29 + .2, -.42, .0, 2.82, 3.16, .02, M)
    O.moldura(T, -w - .1, w + .1, h - .55, M, .75)


def templo_v(B, N_):
    z = 25.2; h = 5.8; x0, x1, L = -2.0, 2.0, 10.95
    B["sillar"].caja(x0, x1, -L, L, z, z + h)
    for lado, gira in ((x0, -math.pi / 2), (x1, math.pi / 2)):
        M = Matrix.Translation((lado, 0, z)) @ Matrix.Rotation(gira, 4, "Z"); T = B["talla"]
        O.moldura(T, -L - .1, L + .1, .0, M, .55, sal=.18); O.moldura(T, -L - .1, L + .1, 3.2, M, .8); O.moldura(T, -L - .1, L + .1, h - .6, M, .85)
        for a, b in ((-9.6, -5.2), (-3.9, -1.6), (1.6, 3.9), (5.2, 9.6)): O.celosia(T, a, b, .55, 2.95, M, .48)
        for c in ((-7.4, 7.4) if gira > 0 else (0,)): N_.caja(c - .75, c + .75, -.07, .1, .1, 2.5, M=M)
        for c in (-8.5, -4.5, 0, 4.5, 8.5): O.mascaron(T, c, 4.35, .95, M, con_nariz=True)


def templo_i(B, N_, ys=((-21, -6.2), (6.2, 21))):
    """Templo I: fachada poniente a nivel del patio, con tamborcillos y puertas."""
    xw = px(352, 0)[0]
    for a, b in ys:
        M = Matrix.Translation((xw, 0, 1.2)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"); B["sillar"].caja(xw, xw + 8, a, b, 0, 7.6)
        B["sillar"].caja(xw - 1.6, xw, a, b, 0, 1.2); T = B["talla"]; u0, u1 = -b, -a
        O.moldura(T, u0, u1, 0, M, .6, sal=.2); O.moldura(T, u0, u1, 3.0, M, .9); O.moldura(T, u0, u1, 5.75, M, .9)
        n = 3; d = (u1 - u0) / n
        for i in range(n):
            c = u0 + (i + .5) * d; N_.caja(c - .75, c + .75, -.05, .1, .1, 2.75, M=M)
            for s in (-1, 1): O.columnillas(T, *sorted((c + s * 1.15, c + s * (d / 2 - .25))), .4, 3.0, M, .15)
            O.mascaron(T, c, 4.75, 1.35, M)


def piramide(cols):
    """Volumen final con escalinatas y templos."""
    lofteado("Cuerpo inferior", [(0, -17.0, 22.0, 34.5), (1.0, -17.0, 21.5, 33.9), (7.6, -16.6, 17.6, 28.8), (14, -12.9, 13.9, 23.7), (19.3, -10.2, 10.9, 19.4)], cols["pir"])
    lofteado("Borde inferior", [(19.0, -10.7, 11.4, 19.9), (19.75, -10.6, 11.3, 19.8)], cols["pir"])
    lofteado("Cuerpo superior", [(19.3, -9.0, 9.2, 16.4), (23.4, -7.2, 7.6, 14.5)], cols["pir"])
    lofteado("Borde superior", [(23.1, -7.6, 8.0, 14.9), (23.75, -7.5, 7.9, 14.8)], cols["pir"])
    B = {k: Bloques() for k in ("sillar", "talla", "esc")}; N_ = Bloques()
    B["sillar"].caja(-5.6, 5.6, -13.4, 13.4, 23.4, 25.18)
    escalera(B["esc"], 25.0, 0, 3.6, 25.2, -8.8, 8.8, 90)                      # oriente
    escalera(B["esc"], px(53, 0)[0], 0, px(505, 0)[0], 18.0, -5.2, 5.2, 62)       # poniente
    B["sillar"].caja(px(505, 0)[0], -5, -5.15, 5.15, 12, 17.98)
    for s in (-1, 1):                                                            # escaleras angostas junto al Templo IV
        y0, y1 = sorted((s * 3.8, s * 6.3)); escalera(B["esc"], -13.0, 17.6, -5.6, 25.2, y0, y1, 26)
        for k in range(8):                                                       # mascarones en las alfardas del poniente
            f = (k + .6) / 8.4; x = px(53, 0)[0] + f * (px(505, 0)[0] - px(53, 0)[0]); M = Matrix.Translation((x + 1.5, s * 5.2, f * 18 - 1.5)) @ Matrix.Rotation(0 if s < 0 else math.pi, 4, "Z")
            O.mascaron(B["talla"], 0, 0, 1.0, M)
    templo_iv(B, N_); templo_v(B, N_); templo_i(B, N_)
    N_.prisma([(-.75, 0), (.75, 0), (.75, 1.7), (.2, 2.9), (-.2, 2.9), (-.75, 1.7)], -.12, 1.6, Matrix.Translation((7.45, 0, 20.1)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    B["sillar"].objeto("Muros", cols["sillar"]); B["talla"].objeto("Mosaico", cols["talla"]); B["esc"].objeto("Escalinatas", cols["esc"]); N_.objeto("Vanos", cols["neg"])


def entorno(cols, hueco=46):
    o = lofteado("Plataforma", [(-.9, -33, 29, 40), (0, -32.6, 28.6, 39.6)], cols["estuco"], p=3.5)
    S_ = Bloques(); S_.caja(-80, -30, -34, 30, -1.4, -.55); S_.objeto('Patio de los Pájaros', cols['estuco'])
    B = Bloques(); B.caja(-9000, 9000, -9000, 9000, -1.5, -.75); B.objeto("Terreno", cols["hierba"]); horizonte(dosel())
    r = np.random.default_rng(3); P = r.uniform(-330, 330, (8200, 2)); d = np.hypot(P[:, 0] + 6, P[:, 1] * .85)
    pat = (P[:, 0] < -20) & (P[:, 0] > -105) & (abs(P[:, 1] + 12) < 58)
    pat |= (P[:, 1] < -50) & (P[:, 1] > -125) & (abs(P[:, 0]) < 34)
    P = P[(d > hueco + r.normal(0, 4, len(P))) & ~pat]; selva(P, np.full(len(P), -.8), r=(2.6, 5.0))


def dosel(): return material('Dosel', 'hoja', 26, tinte=((.74, .84, .50), .8), relieve=1.6, detalle=.8, brillo=1.45)


def materiales():
    return dict(pir=material("Mampostería", "piramide", uv=True, escala_uv=6, relieve=1.3), sillar=material("Sillar", "sillar", 4.2),
                talla=material("Piedra tallada", "talla", 3.0), esc=material("Escalones", "piramide", 7.0, tinte=((.98, .93, .84), .5), relieve=.7),
                neg=material("Vano", color=(.012, .010, .008), bruma=False), estuco=material("Estuco", "estuco", 14, tinte=((.74, .68, .56), .85), detalle=.6),
                hierba=material("Hierba", "hierba", 30, tinte=((.86, .88, .66), .6), detalle=.7))


def toma_a(a):
    s = nueva(14); m = materiales(); piramide(m); entorno(m); cielo((38, 238), .8, 5.0, giro=150)
    cam = camara(30); n = 108
    cur = bpy.data.curves.new("Planta", "CURVE"); cur.dimensions = "3D"; sp = cur.splines.new("POLY"); k = 160
    t = np.linspace(-np.pi / 2, 1.5 * np.pi, k); f = lambda v: np.sign(v) * np.abs(v) ** (2 / 2.5)
    x, y = 2.5 + 20.1 * f(np.cos(t)), 35.1 * f(np.sin(t)); sp.points.add(k - 1)
    for p, a_, b_ in zip(sp.points, x, y): p.co = (a_, b_, .35, 1)
    cur.bevel_depth = .26; cur.materials.append(material("Oro", color=(1.0, .72, .26), emision=2.2, bruma=False)); ob = bpy.data.objects.new("Planta", cur); s.collection.objects.link(ob)
    def cuadro(i, t):
        P = trayecto([(0, (-63, -34, 5.5)), (1.4, (-61, -36, 15)), (2.8, (-4, -9, 142)), (3.6, (2.4, -.5, 150))], t)
        u = suave((t - 1.0) / 1.7); mira_arriba(cam, P, trayecto([(0, (-2, 2, 15)), (1.4, (0, 0, 12)), (2.8, (2, 0, 4)), (3.6, (2.5, 0, 4))], t), (0, u, 1.0001 - u))
        cur.bevel_factor_end = suave((t - 1.9) / 1.3); ob.hide_render = t < 1.9
    marcas = lambda i, t: dict(n=proyecta(cam, (2.5, 35.1, .4)), s=proyecta(cam, (2.5, -35.1, .4)), e=proyecta(cam, (26, 0, .4)), o=proyecta(cam, (-27, 0, .4)))
    return "adivino_a", n, cuadro, marcas


ETAPAS = {  # contornos del corte (px): niveles (y, x_oeste, x_este) y semieje N-S hipotético (m)
    "II": dict(tinte=(1.02, .80, .36), cuerpo=[(1100, 709, 1758, 29), (490, 937, 1180, 12)], templo=(953, 1086, 490, 322, 8.5), boveda=[(977, 1070, 488, 408, 346)]),
    "III": dict(tinte=(1.0, .50, .27), cuerpo=[(1061, 655, 727, 27), (829, 655, 814, 24), (828, 492, 815, 23.9), (725, 491, 853, 20), (680, 510, 870, 18), (523, 605, 929, 13), (490, 640, 941, 11.5)], templo=(765, 955, 490, 300, 7), boveda=[(783, 865, 457, 380, 325), (886, 930, 457, 380, 325)], cresta=(928, 955, 300, 182, 5), piso=(697, 955, 491, 456, 8)),
    "IV": dict(tinte=(.90, .90, .60), cuerpo=[(1100, 53, 420, 5.2), (829, 200, 500, 5.2), (549, 400, 620, 5.2), (468, 505, 700, 5.2)], templo=(602, 765, 462, 208, 3.75), boveda=[(668, 752, 460, 303, 245)], piso=(765, 930, 300, 208, 3.75)),
    "V": dict(tinte=(.70, .64, .62), cuerpo=[(1100, 1758, 1862, 8.8), (490, 1180, 1342, 8.8), (322, 955, 1196, 8.8), (208, 955, 1100, 8.8)], templo=(905, 1044, 208, 0, 10.95), boveda=[(934, 1014, 172, 88, 20)]),
}


def toma_b(a):
    s = nueva(14); m = materiales(); entorno(m, 52); cielo((44, 200), .85, 4.8, giro=250); cam = camara(40); n = 150
    def tint(nombre, t, base="sillar", uv=False): return material(nombre, base, 4.2, tinte=(t, .85), uv=uv, escala_uv=6)
    osc = material("Bóveda", color=(.05, .04, .032), bruma=False); G = {}
    def boveda(x0, x1, yb, yi, yc, B):          # sección de bóveda maya (arco falso)
        (a, zb), (b, zi), (c_, zc) = px(x0, yb), px(x1, yi), px((x0 + x1) / 2, yc); w = (b - a) * .09
        B.prisma([(a, zb), (b, zb), (b, zi), (c_ + w, zc), (c_ - w, zc), (a, zi)], -.06, .3)
    # Etapa I
    t1 = (1.0, .74, .55); m1, m1t = tint("Etapa I", t1), material("Etapa I talla", "talla", 3, tinte=(t1, .85)); g = []
    B, T, K = Bloques(), Bloques(), Bloques(); x0, x1 = px(352, 0)[0], px(655, 0)[0]
    B.caja(px(111, 0)[0], px(709, 0)[0], 0, 24, 0, 1.15); B.caja(x0, x1, 0, 21, 1.15, px(0, 829)[1])
    boveda(398, 498, 1030, 937, 866, K); boveda(526, 626, 1030, 937, 866, K)
    M = Matrix.Translation((x0, 0, 1.2)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    for zz, e in ((0, .6), (3.0, .9), (5.75, .9)): O.moldura(T, -21, 0, zz, M, e)
    for i in range(4):
        c = -2.7 - i * 5.2; K.caja(c - .75, c + .75, -.05, .1, .1, 2.75, M=M); O.columnillas(T, c - 2.3, c - 1.1, .5, 3, M, .15); O.columnillas(T, c + 1.1, c + 2.3, .5, 3, M, .15); O.mascaron(T, c, 4.75, 1.35, M)
    G["I"] = [B.objeto("I", m1), T.objeto("I talla", m1t), K.objeto("I vanos", osc)]
    for k, d in ETAPAS.items():
        mt = tint("Etapa " + k, d["tinte"]); mu = material("Etapa %s cuerpo" % k, "piramide", uv=True, escala_uv=6, tinte=(d["tinte"], .85), relieve=1.3); mm = material("Etapa %s talla" % k, "talla", 3, tinte=(d["tinte"], .85))
        B, T, K = Bloques(), Bloques(), Bloques(); obs = []
        niv = [(px(0, y)[1], px(w, 0)[0], px(e, 0)[0], L) for y, w, e, L in d["cuerpo"]]; niv[0] = (0.0 if k != "III" else niv[0][0], *niv[0][1:])
        if k in ("II", "III"): obs.append(lofteado("Cuerpo " + k, niv, mu, medio=True))
        elif k == "IV":
            escalera(B, niv[0][1], 0, niv[-1][1], niv[-1][0], .12, 5.2, 60); poli = [(w, z) for z, w, e, L in niv] + [(e, z) for z, w, e, L in niv[::-1]]; B.prisma(poli, 0.0, 5.1)
            for j in range(8):
                f = (j + .6) / 8.4; O.mascaron(T, 0, 0, 1.0, Matrix.Translation((niv[0][1] + f * (niv[-1][1] - niv[0][1]) + 1.5, 5.2, f * 18 - 1.5)) @ Matrix.Rotation(math.pi, 4, "Z"))
        else:
            escalera(B, niv[0][2], 0, niv[-1][2], niv[-1][0], .12, 8.8, 90); B.prisma([(w, z) for z, w, e, L in niv] + [(e, z) for z, w, e, L in niv[::-1]], 0.0, 8.7)
            obs.append(lofteado("Cuerpo V", [(0, -16.6, 22, 34.5), (7.6, -16.4, 17.6, 28.8), (19.3, -10.2, 10.9, 19.4)], mu, medio=True)); obs.append(lofteado("Cuerpo V alto", [(19.3, -9, 9.2, 16.4), (23.4, -7.2, 7.6, 14.5)], mu, medio=True)); B.caja(-5.6, 5.6, .09, 13.4, 23.4, 25.15)
            for ob in obs:                 # el cuerpo que envuelve a las etapas previas queda detrás del plano de corte
                ob.location.y = .0
        x0, x1, yb, yt, L = d["templo"]; (xa, zb), (xb, zt) = px(x0, yb), px(x1, yt); B.caja(xa, xb, -.02, L, zb, zt)
        for bv in d["boveda"]: boveda(*bv, K)
        for ex in ("cresta", "piso"):
            if ex in d: x0_, x1_, y0_, y1_, L_ = d[ex]; B.caja(px(x0_, 0)[0], px(x1_, 0)[0], 0, L_, px(0, y0_)[1], px(0, y1_)[1])
        cara, gira = (xb, math.pi / 2) if k == "II" else (xa, -math.pi / 2); M = Matrix.Translation((cara, 0, zb)) @ Matrix.Rotation(gira, 4, "Z"); u0, u1 = (0, L) if k == "II" else (-L, 0); H = zt - zb
        for zz, e in ((H * .48, .7), (H - .55, .75)): O.moldura(T, u0, u1, zz, M, e)
        if k == "IV":
            for j in range(4): O.mascaron(T, -L + .85, .75 + j * 1.22, 1.05, M)
        if k == "V":
            for c in (-8.5, -4.5): O.mascaron(T, c, 4.35, .95, M)
            O.celosia(T, -9.6, -5.2, .55, 2.6, M, .48); O.celosia(T, -3.9, -1.2, .55, 2.6, M, .48)
        obs += [B.objeto(k, mt), T.objeto(k + " talla", mm), K.objeto(k + " vanos", osc)]; G[k] = [o for o in obs if o]
    # El cuerpo de la etapa V tapa a las anteriores en el corte: se recorta hacia atrás para que el plano muestre cada relleno
    for o in G["V"]:
        if o.name.startswith("Cuerpo V"): o.location.y = .35
    for j, k in enumerate(G):
        for o in G[k]: o.location.y += -.24 + .06 * j - (.022 if o.name.endswith("vanos") else 0)
    ini = {"I": -1, "II": .75, "III": 1.35, "IV": 1.95, "V": 2.55}
    def cuadro(i, t):
        for k, obs in G.items():
            u = suave((t - ini[k]) / .55)
            for o in obs: o.hide_render = u < (.82 if o.name.endswith("vanos") else .02); o.scale.z = max(u, .02)
        P = trayecto([(0, (-20, -92, 20)), (3.4, (-7, -96, 22)), (5, (-3, -96, 23))], t); mira(cam, P, trayecto([(0, (-3, 0, 14)), (5, (-.6, 0, 15))], t))
    cen = {"I": px(505, 930), "II": px(1021, 440), "III": px(824, 415), "IV": px(712, 380), "V": px(974, 130)}
    marcas = lambda i, t: {k: proyecta(cam, (v[0], -.1, v[1])) for k, v in cen.items()} | {"base_o": proyecta(cam, (-26, 0, 0)), "base_e": proyecta(cam, (25, 0, 0))}
    return "adivino_b", n, cuadro, marcas


if __name__ == "__main__":
    a = argumentos(); toma, n, cuadro, marcas = {"a": toma_a, "b": toma_b}[a.toma](a)
    if a.guardar: cuadro(int(n * .25) if a.toma == "a" else n - 1, 1.0 if a.toma == "a" else 4.9); guarda("adivino" if a.toma == "a" else "adivino_etapas")
    else: rinde(toma, n, cuadro, a, marcas)
