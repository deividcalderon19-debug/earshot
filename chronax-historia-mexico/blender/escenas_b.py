"""Reconstrucciones de los actos II a V. Uso: python blender/escenas_b.py <escena> [<escena> …]
Son escenas tipo, compuestas a partir de fuentes generales; ninguna pretende ser el levantamiento de un edificio."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import *
from escenas_a import sierra_cuenca, nieve, recinto, choza, casas_patio, cabeza_glb

OSC = ["#2A2626", "#3A2C24", "#2B3440", "#4A3A2C", "#5A2E26", "#3C4238"]; CLARO = ["#F1EBDD", "#EAE2D0", "#D9CDB4", "#C9B48C"]
FU = RAIZ / "blender" / "fuentes"


# ------------------------------------------------------------ piezas de arquitectura virreinal
def salomonica(o, x, y, z, h, r, mat, vueltas=4, n=14, m=64, base=True):
    vs, fs = [], []
    for j in range(m + 1):
        t = j / m; a0 = 2 * pi * vueltas * t; rr = r * (.78 - .1 * t); cx, cy = x + r * .28 * math.cos(a0), y + r * .28 * math.sin(a0)
        for i in range(n): a = 2 * pi * i / n; vs.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z + h * (.08 + .8 * t)))
    for j in range(m):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o.malla(vs, fs, mat, True)
    o.caja(x, y, z, r * 2.5, r * 2.5, h * .05, mat); o.cil(x, y, z + h * .05, r * 1.15, h * .03, mat, r, n=16); o.giro(x, y, z + h * .87, [(r * .7, 0), (r * 1.0, h * .05), (r * 1.25, h * .09)], mat, 14); o.caja(x, y, z + h * .96, r * 2.6, r * 2.6, h * .04, mat)


def estipite(o, x, y, z, h, w, mat):
    for a, b, zz, hh in ((1.2, 1.2, 0, .06), (.6, 1.15, .06, .42), (1.2, 1.2, .48, .05), (.9, .9, .53, .13), (1.25, 1.25, .66, .04), (.8, .95, .7, .16), (1.0, 1.3, .86, .09), (1.4, 1.4, .95, .05)): o.tronco(x, y, z + zz * h, w * a, w * a, hh * h, mat, w * b, w * b)
    for q in (.5, .6, .78): o.esfera(x, y - w * .5, z + q * h, w * .3, mat, n=9, m=6)


def santo(o, x, y, z, h, mat):
    k = h / 1.7; o.giro(x, y, z, [(.3 * k, 0), (.24 * k, .5 * k), (.22 * k, 1.0 * k), (.25 * k, 1.28 * k), (.1 * k, 1.42 * k)], mat, 12); o.esfera(x, y, z + 1.55 * k, .12 * k, mat, .9, 1, 1.2, 10, 7)
    for q in (-1, 1): o.tubo((x + q * .22 * k, y, z + 1.3 * k), (x + q * .2 * k, y - .22 * k, z + 1.0 * k), .06 * k, mat)


def nicho(o, x, y, z, w, h, mat, osc, con=True):
    o.perfil_y([(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(pi * i / 12), h - w / 2 + w / 2 * math.sin(pi * i / 12)) for i in range(13)], y - .03, .06, osc, x, z)
    if con: santo(o, x, y - .22 * w, z + .05 * h, h * .74, mat)
    o.caja(x, y - .1 * w, z - .06 * h, w * 1.25, w * .5, .07 * h, mat)
    for i in range(13): a = pi * i / 12; o.esfera(x + (w / 2 + .05) * math.cos(a), y - .05, z + h - w / 2 + (w / 2 + .05) * math.sin(a), .055 * w, mat, n=7, m=5)


def cornisa(o, x, y, z, w, d, h, mat, quiebres=()):
    for k, (e, hh) in enumerate(((0, .3), (.12, .2), (.28, .25), (.42, .25))): o.caja(x, y, z + sum((.3, .2, .25, .25)[:k]) * h, w + e * h * 2, d + e * h * 2, hh * h, mat)
    for q in quiebres: o.caja(q, y - d * .35, z, h * 1.3, d * .8, h, mat)
    n = int(w / (h * .7))
    for i in range(n): o.caja(x - w / 2 + (i + .5) * w / n, y - d / 2 - h * .1, z + h * .32, h * .22, h * .3, h * .2, mat)


def follaje(o, x, y, z, w, h, mat, r, n=40, t=.12):
    for _ in range(n): a = r.uniform(-1, 1); o.esfera(x + a * w / 2, y, z + r.random() * h, t * r.uniform(.6, 1.3), mat, 1.2, .5, r.uniform(.7, 1.3), 7, 5)


def portada(o, x, y, z, w, alturas, mat, osc, r, tipo="salomonica", calles=1, puerta=True, cuadros=None, prof=1.0, orn=1.0):
    """cuerpos superpuestos con columnas pareadas, nichos y cornisas quebradas. calles = calles laterales por lado"""
    zz = z; W = w
    for c, h in enumerate(alturas):
        o.caja(x, y + prof * .5, zz, W, prof, h, mat); hc = h * .86; cen = W * (.34 if calles == 1 else .26); lat = (W - cen) / 2 / calles; cols = [cen / 2 + k * lat for k in range(calles + 1)]
        for s in (-1, 1):
            for k, q in enumerate(cols):
                q2 = q - (.0 if k == 0 else lat * .1); rr = W * (.021 if calles == 1 else .015); d = y - rr * 2.0
                o.caja(x + s * q2, d, zz, rr * 3.6, rr * 4.4, hc * .16, mat)
                for e in ((-1, 1) if calles == 1 and k == 0 else (0,)):
                    if tipo == "salomonica": salomonica(o, x + s * q2 + e * rr * 1.6, d, zz + hc * .16, hc * .84, rr, mat)
                    else: estipite(o, x + s * q2 + e * rr * 1.6, d, zz + hc * .16, hc * .84, rr * 2.2, mat)
            for k in range(calles):
                a = x + s * (cols[k] + cols[k + 1]) / 2 - s * lat * .02; nw = lat * .42
                if cuadros and (c + k) % 2: o.caja(a, y - .06, zz + hc * .2, lat * .62, .14, hc * .66, mat); o.caja(a, y - .15, zz + hc * .24, lat * .52, .05, hc * .58, cuadros)
                else: nicho(o, a, y - .02, zz + hc * .26, nw, min(hc * .5, nw * 2.6), mat, osc)
                follaje(o, a, y - .05, zz + hc * .82, lat * .6, hc * .12, mat, r, int(16 * orn), W * .008); follaje(o, a, y - .05, zz + hc * .06, lat * .6, hc * .1, mat, r, int(12 * orn), W * .008)
        if c == 0 and puerta:
            pw, ph = cen * .62, hc * .78; o.perfil_y([(-pw / 2, 0), (pw / 2, 0)] + [(pw / 2 * math.cos(pi * i / 16), ph - pw / 2 + pw / 2 * math.sin(pi * i / 16)) for i in range(17)], y - .06, .12, osc, x, zz)
            for i in range(17): a = pi * i / 16; o.caja(x + (pw / 2 + .18) * math.cos(a), y - .12, zz + ph - pw / 2 + (pw / 2 + .18) * math.sin(a) - .1, W * .022, .3, W * .022, mat)
            for s in (-1, 1): o.caja(x + s * (pw / 2 + .18), y - .1, zz, W * .022, .3, ph - pw / 2, mat)
        elif c == len(alturas) - 1 and puerta:
            R = cen * .26; o.perfil_y([(R * math.cos(2 * pi * i / 28), R * math.sin(2 * pi * i / 28)) for i in range(28)], y - .06, .12, osc, x, zz + hc * .52)
            for i in range(26): a = 2 * pi * i / 26; o.esfera(x + (R + .12) * math.cos(a), y - .1, zz + hc * .52 + (R + .12) * math.sin(a), R * .16, mat, n=8, m=6)
        else:
            nicho(o, x, y - .02, zz + hc * .14, cen * .4, hc * .74, mat, osc); follaje(o, x, y - .05, zz + hc * .86, cen * .7, hc * .12, mat, r, int(26 * orn), W * .009)
        cornisa(o, x, y + prof * .3, zz + hc, W * 1.02, prof * 1.3, h - hc, mat, [x + s * q for s in (-1, 1) for q in cols]); zz += h; W *= .97 if c < len(alturas) - 2 else .9
    return zz


def remate(o, x, y, z, w, h, mat, r, osc=None):
    pts = [(-w / 2, 0), (w / 2, 0), (w * .47, h * .16), (w * .36, h * .22), (w * .33, h * .46), (w * .24, h * .58), (w * .18, h * .8), (w * .09, h * .92), (0, h)]; pts += [(-a, b) for a, b in pts[2:-1]][::-1]
    o.perfil_y(pts, y, .9, mat, x, z); follaje(o, x, y - .5, z + h * .1, w * .55, h * .7, mat, r, 60, w * .012); 
    if osc: nicho(o, x, y - .46, z + h * .16, w * .16, h * .5, mat, osc)
    for s in (-1, 1): o.giro(x + s * w * .44, y, z + h * .16, [(w * .02, 0), (w * .035, h * .1), (w * .015, h * .2), (.02, h * .34)], mat, 12)
    o.caja(x, y, z + h, .14, .14, h * .22, mat); o.caja(x, y, z + h * 1.12, h * .13, .14, .14, mat)


def torre(o, x, y, z, a, hb, mat, orn, cuerpos=2, hc=None, cupula=None, r=None):
    """cubo liso, campanarios con vanos y remate"""
    osc = liso("#17110D"); o.caja(x, y, z, a, a, hb, mat); cornisa(o, x, y, z + hb, a, a, a * .13, orn); zz = z + hb + a * .13; w = a * .9; hc = hc or a * 1.05
    for c in range(cuerpos):
        o.caja(x, y, zz, w * .8, w * .8, hc, orn)
        for g in range(4):
            ca, sa = math.cos(g * pi / 2), math.sin(g * pi / 2); L = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
            px, py = L(0, -w * .405); vw = w * .3; o.perfil_y([(-vw / 2, 0), (vw / 2, 0)] + [(vw / 2 * math.cos(pi * i / 10), hc * .55 + vw / 2 * math.sin(pi * i / 10)) for i in range(11)], -w * .405, .08, osc, 0, zz + hc * .08, g * pi / 2, x, y)
            for q in (-1, 1):
                px, py = L(q * w * .36, -w * .4); (salomonica(o, px, py, zz, hc * .9, w * .045, orn, 3, 10, 34) if c % 2 == 0 else estipite(o, px, py, zz, hc * .9, w * .09, orn)); px, py = L(q * w * .24, -w * .41); o.cil(px, py, zz, w * .035, hc * .9, orn, n=10)
        cornisa(o, x, y, zz + hc * .9, w * .92, w * .92, hc * .13, orn)
        for sx in (-1, 1):
            for sy in (-1, 1): o.giro(x + sx * w * .44, y + sy * w * .44, zz + hc * 1.03, [(w * .035, 0), (w * .05, w * .06), (w * .02, w * .13), (.02, w * .24)], orn, 10)
        o.giro(x, y, zz + hc * .2, [(w * .1, 0), (w * .085, w * .08), (w * .05, w * .15), (.02, w * .17)], metal("#6E5A34", .5), 14) ; zz += hc * 1.03; w *= .78; hc *= .82
    cu = cupula or orn; o.giro(x, y, zz, [(w * .46, 0), (w * .46, w * .1), (w * .42, w * .3), (w * .3, w * .5), (w * .12, w * .62), (w * .1, w * .8), (.03, w * .95)], cu, 24); o.caja(x, y, zz + w * .95, .12, .12, w * .3, orn); o.caja(x, y, zz + w * 1.1, w * .16, .12, .12, orn)
    return zz + w


def cupula(o, x, y, z, r, mat, orn, tambor=.8):
    o.cil(x, y, z, r * 1.06, r * tambor, orn, n=8, suave=False, g=pi / 8)
    for k in range(8): a = k * pi / 4; o.caja(x + r * .99 * math.cos(a), y + r * .99 * math.sin(a), z + r * tambor * .2, .14, r * .3, r * tambor * .6, liso("#17110D"), g=a)
    o.cil(x, y, z + r * tambor, r * 1.14, r * .08, orn, n=8, suave=False, g=pi / 8); o.esfera(x, y, z + r * (tambor + .08), r, mat, 1, 1, .92, 40, 14, z0=.5)
    for k in range(8):
        for j in range(12): t0 = pi / 2 * j / 12; a = k * pi / 4 + pi / 8; o.esfera(x + r * 1.01 * math.cos(a) * math.cos(t0), y + r * 1.01 * math.sin(a) * math.cos(t0), z + r * (tambor + .08) + r * .94 * math.sin(t0), r * .05, orn, n=6, m=4)
    zt = z + r * (tambor + 1.0); o.cil(x, y, zt, r * .2, r * .36, orn, n=8); o.giro(x, y, zt + r * .36, [(r * .24, 0), (r * .18, r * .12), (.02, r * .3)], mat, 12); o.caja(x, y, zt + r * .6, .1, .1, r * .3, orn)


def casona(o, x, y, a, b, h, r, pisos=2, color=None, g=0.0, portal=None):
    c = color or r.choice(["#D8C6A4", "#C98E6A", "#E3D8C0", "#B9785A", "#D2B98C", "#C7B39A"]); e = estuco(c, None, .5, .5); pi_ = estuco("#B7A78C", None, .5, .7); osc = liso("#1E1713"); ma = madera("#4A3220", "#2A1B10"); o.caja(x, y, 0, a, b, h, e, g=g); o.caja(x, y, h, a + .5, b + .5, .35, pi_, g=g); o.caja(x, y, h + .35, a, b, .7, e, g=g)
    ca, sa = math.cos(g), math.sin(g); hp = h / pisos
    for lado, (L, D) in enumerate(((a, b), (b, a), (a, b), (b, a))):
        gg = g + lado * pi / 2; c1, s1 = math.cos(gg), math.sin(gg); n = max(1, int(L / 3.6))
        for i in range(n):
            u = -L / 2 + (i + .5) * L / n
            for p in range(pisos):
                v = -D / 2 - .03; px, py = x + c1 * u - s1 * v, y + s1 * u + c1 * v; hh = hp * .62 if p == 0 else hp * .58
                o.caja(px, py, p * hp + (.05 if p == 0 else hp * .12), 1.25, .1, hh, osc if r.random() < .6 else ma, g=gg); o.caja(px, py, p * hp + (.05 if p == 0 else hp * .12) + hh, 1.75, .3, .22, pi_, g=gg)
                if p: v = -D / 2 - .45; px, py = x + c1 * u - s1 * v, y + s1 * u + c1 * v; o.caja(px, py, p * hp + hp * .06, 1.9, .9, .12, pi_, g=gg); o.caja(px, py, p * hp + hp * .06 + .9, 1.9, .9, .05, osc, g=gg)


def catedral(o, x, y, z, k=1.0, r=None):
    """volumetría de la catedral de México, concluida en 1813"""
    r = r or random.Random(2); m = piedra("#B7A78C", "#9C8C72", "#7A6B55", 1.6, .7, .03); c = estuco("#D5C8AC", None, .5, .4); az = estuco("#B07A4C", None, .5, .4); osc = liso("#17110D")
    o.caja(x, y + 54, z, 54, 100, 17, m); o.caja(x, y + 54, z + 17, 20, 104, 9, m); o.caja(x, y + 62, z + 17, 50, 20, 9, m)
    for s in (-1, 1):
        for q in range(7): o.caja(x + s * 25, y + 14 + q * 13, z + 17, 4, 2, 4, m)
    cupula(o, x, y + 62, z + 26, 9, az, c, .8)
    for s in (-1, 1):
        X = x + s * 27.5; o.caja(X, y, z, 14, 14, 26, m); cornisa(o, X, y, z + 26, 14, 14, 1.6, c); zz = z + 27.6
        for w, h in ((12.6, 13), (10.2, 9)):
            o.caja(X, y, zz, w * .82, w * .82, h, m)
            for g in range(4):
                for q in (-1, 0, 1):
                    ca, sa = math.cos(g * pi / 2), math.sin(g * pi / 2)
                    if w > 11 or q == 0: o.perfil_y([(-1.1, 0), (1.1, 0)] + [(1.1 * math.cos(pi * i / 8), h * .6 + 1.1 * math.sin(pi * i / 8)) for i in range(9)], -w * .413, .1, osc, q * 3.3, zz + 1, g * pi / 2, X, y)
                for q in (-1.5, -.5, .5, 1.5): u, v = q * w * .26, -w * .45; o.cil(X + ca * u - sa * v, y + sa * u + ca * v, zz, .5, h * .9, c, n=12)
            cornisa(o, X, y, zz + h * .9, w, w, h * .12, c); zz += h * 1.02
        o.giro(X, y, zz, [(5.2, 0), (5.4, 1), (5.0, 3.2), (3.8, 5.6), (2.7, 7.6), (2.4, 9.2), (1.3, 10), (1.4, 11.4), (.2, 13)], c, 28); o.caja(X, y, zz + 13, .25, .25, 3, osc); o.caja(X, y, zz + 14.6, 1.4, .25, .25, osc)
    for q, w, h in ((-14, 11, 20), (0, 13, 26), (14, 11, 20)):
        o.caja(x + q, y - 1, z, w, 10, h, m); o.arco(x + q, y - 6.4, z, w * .42, h * .42, w * .7, 1, c); o.caja(x + q, y - 6.1, z, w * .42, .2, h * .38, osc)
        for s in (-1, 1):
            for e in (0, 1): o.cil(x + q + s * w * (.32 + e * .1), y - 7, z + 1, .55, h * .42, c, n=14); o.cil(x + q + s * w * (.32 + e * .1), y - 7, z + h * .55, .45, h * .3, c, n=14)
        cornisa(o, x + q, y - 5.6, z + h * .47, w, 2.4, 1.2, c); o.caja(x + q, y - 6.3, z + h * .56, w * .34, .5, h * .28, c); cornisa(o, x + q, y - 5, z + h * .9, w, 2.4, 1.2, c)
    for s in (-1, 1): o.perfil_y([(0, 0), (s * 6, 0), (s * 5.6, 1.6), (s * 3.4, 2.4), (s * 1.6, 4.6), (0, 6.5)][::s], y - 4, 1.4, c, x + s * 7, z + 20)
    o.caja(x, y - 4, z + 26, 7, 5, 5, c); o.cil(x, y - 6.7, z + 28.6, 1.4, .001, osc, n=24); o.perfil_y([(1.5 * math.cos(2 * pi * i / 24), 1.5 * math.sin(2 * pi * i / 24)) for i in range(24)], y - 6.6, .1, osc, x, z + 28.6)
    for q in (-2.5, 0, 2.5): santo(o, x + q, y - 4.5, z + 31 + (1.4 if q == 0 else 0), 3.2, c)
    # Sagrario
    X = x + 52; o.caja(X, y + 22, z, 34, 40, 11, estuco("#8E4A38", None, .5, .5)); o.caja(X, y + 22, z + 11, 14, 40, 6, estuco("#8E4A38", None, .5, .5)); cupula(o, X, y + 22, z + 16, 5, az, c); portada(o, X, y + 1.6, z, 13, [8.5, 7.5], c, osc, r, "estipite", 1, orn=.5); remate(o, X, y + 1.5, z + 16, 11, 4, c, r)


def carreta(o, x, y, g=0.0):
    ma = madera("#6A4A2C", "#3A2616"); c, s = math.cos(g), math.sin(g); o.caja(x, y, .9, 2.8, 1.4, .7, ma, g=g)
    for q in (-1, 1):
        px, py = x - s * q * .8, y + c * q * .8
        for k in range(8): a = k * pi / 4; o.tubo((px, py, .75), (px + c * .7 * math.cos(a), py + s * .7 * math.cos(a), .75 + .7 * math.sin(a)), .035, ma, n=5)
        for k in range(16): a, b = k * pi / 8, (k + 1) * pi / 8; o.tubo((px + c * .74 * math.cos(a), py + s * .74 * math.cos(a), .75 + .74 * math.sin(a)), (px + c * .74 * math.cos(b), py + s * .74 * math.cos(b), .75 + .74 * math.sin(b)), .05, ma, n=5)


# ------------------------------------------------------------ Acto II
def barco():
    limpia(); cielo(15, 285, nubes=.75, cenit="#3E6480", horizonte="#EFC592", sol=4.4, color_sol="#FFD6A4", fuerza=.24); r = random.Random(31)
    def mar(X, Y): a = np.exp(-(np.hypot(X, Y) / 900) ** 2); return a * (.55 * np.sin(X * .11 + Y * .05) + .4 * np.sin(X * .05 - Y * .13 + 1) + 1.1 * (ruido2(X / 7, Y / 11, 4) - .5) + .5 * (ruido2(X / 2.2, Y / 3, 3) - .5))
    rejilla(420, 900, mar, agua("#2E6470", .16, 1.6, .16)); rejilla(30000, 2, lambda X, Y: X * 0 - .7, agua("#2E6470", .16, .4, .2))
    def nao(cx, cy, g, e):
        col = coleccion(f"nao{cx:.0f}"); o = Obra(col); ma = madera("#6E482A", "#33200F", .8); mb = madera("#3E2817", "#1E120A", .8); mc = madera("#8A6238", "#4E3218"); ve = estuco("#E6DAC0", "#B9A67E", .4, .35, .95); cu = liso("#2A1D12")
        # casco: cuadernas interpoladas, proa hacia +X
        n, k = 40, 14; vs = []
        for i in range(n + 1):
            t = i / n; x = -11 + 22 * t; b = 3.4 * (1 - abs(2 * t - .92) ** 3.0 * (.45 if t < .46 else 1.0)); b = max(b, .06); al = 3.0 + 2.6 * abs(2 * t - .95) ** 2.4; ca = 2.0 * (1 - max(0, t - .86) * 5) if t > .86 else 2.0
            for j in range(k + 1): a = pi * j / k; q = math.cos(a); vs.append((x + (max(0, t - .8) * 5 * (1 - math.sin(a)) * .9), b * (abs(q) ** .55) * (1 if q >= 0 else -1), al - (al + ca) * (math.sin(a) ** .62)))
        for a, b, mt in ((0, k, ma),): o.malla(vs, [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)], mt, True)
        for z, w in ((1.2, .16), (2.2, .2), (3.0, .16)):
            for i in range(n):
                for s in (-1, 1):
                    def P(i): t = i / n; b = 3.4 * (1 - abs(2 * t - .92) ** 3.0 * (.45 if t < .46 else 1.0)); return (-11 + 22 * t + max(0, t - .8) * 4.4, s * (max(b, .06) * .985 + .06), z + 2.4 * abs(2 * t - .95) ** 2.4)
                    o.tubo(P(i), P(i + 1), w * .6, mb, n=5)
        o.caja(0, 0, 2.7, 15, 5.6, .15, mc); o.tronco(-8.2, 0, 3.2, 6, 5.4, 2.6, ma, 6.4, 4.8); o.caja(-8.4, 0, 5.8, 6.6, 5.0, .14, mc); o.tronco(-9.6, 0, 5.9, 3.4, 4.4, 1.8, ma, 3.6, 4.0); o.tronco(9.2, 0, 4.2, 3.6, 3.6, 1.5, ma, 4.4, 3.8); o.caja(9.4, 0, 5.7, 4.6, 4.0, .14, mc)
        for x0, x1, y0, z in ((-11.4, -5.2, 2.45, 5.9), (7.3, 11.5, 1.95, 5.8), (-5, 7, 2.95, 3.1)):
            for s in (-1, 1):
                o.tubo((x0, s * y0, z + .8), (x1, s * y0, z + .8), .06, mb, n=5)
                for q in range(int((x1 - x0) / .8) + 1): o.tubo((x0 + q * .8, s * y0, z), (x0 + q * .8, s * y0, z + .8), .045, mb, n=5)
        pal = [(0, 19, .3), (7.6, 14, .22), (-8, 12.5, .2)]
        for x, h, w in pal: o.tubo((x, 0, 2), (x, 0, 2 + h), w, mc, w * .5, 10)
        o.tubo((10.5, 0, 6), (18, 0, 9.6), .2, mc, .1); o.cil(0, 0, 15.4, .8, .9, ma, 1.0, 16)
        def vela(x, z0, z1, w0, w1, bol, nn=14):
            vs = []
            for i in range(nn + 1):
                for j in range(nn + 1): u, v = i / nn, j / nn; w = w0 + (w1 - w0) * v; vs.append((x + .5 + bol * math.sin(pi * u) ** .7 * math.sin(pi * (.12 + .82 * (1 - v))) , (u - .5) * w, z0 + (z1 - z0) * v))
            o.malla(vs, [(i * (nn + 1) + j, (i + 1) * (nn + 1) + j, (i + 1) * (nn + 1) + j + 1, i * (nn + 1) + j + 1) for i in range(nn) for j in range(nn)], ve, True); o.tubo((x + .3, -w1 * .56, z1), (x + .3, w1 * .56, z1), .13, mc)
        vela(0, 6.4, 15, 11.5, 10.4, 2.6); vela(0, 16.4, 19.6, 5.6, 4.4, 1.2); vela(7.6, 7.4, 13.4, 8, 7.2, 1.8)
        a, b, c = (-4.6, 0, 7.4), (-12.6, 0, 7.6), (-10.6, 0, 16.6); vs = []
        for i in range(13):
            for j in range(13): u, v = i / 12, j / 12; p = [(a[q] * (1 - u) + c[q] * u) * (1 - v) + b[q] * v for q in range(3)]; vs.append((p[0], 1.1 * math.sin(pi * v) * math.sin(pi * min(1, u + .12)) + .2, p[2]))
        o.malla(vs, [(i * 13 + j, (i + 1) * 13 + j, (i + 1) * 13 + j + 1, i * 13 + j + 1) for i in range(12) for j in range(12)], ve, True); o.tubo((-3.6, .1, 6.2), (-11, .1, 17.4), .12, mc)
        for x, h, w in pal:
            for s in (-1, 1):
                for q in range(5): o.tubo((x - .3 - q * .55, s * (2.9 if abs(x) < 5 else 2.1), 3.3 if abs(x) < 5 else 5.4), (x, 0, 2 + h * .8), .028, cu, n=4)
        for p, q in (((17.6, 0, 9.4), (7.6, 0, 15.6)), ((11, 0, 6), (0, 0, 20)), ((0, 0, 20.4), (-8, 0, 13.8)), ((-8, 0, 14), (-11.4, 0, 7))): o.tubo(p, q, .03, cu, n=4)
        o.malla([(0, 0, 21), (-3.2, .5, 20.6), (-2.6, .3, 20.1), (0, 0, 20.2)], [(0, 1, 2, 3)], liso("#B5362A")); o.cierra()
        rz = bpy.data.objects.new("nao", None); bpy.context.scene.collection.objects.link(rz)
        for x in range(11): p = figura(r.choice(["#8C6A45", "#D9CDB4", "#5A2E26", "#3E4A40"]), "pie", None, "#A9744F", None, x % 3, False, "traje"); ob = pon(p, r.uniform(-4, 6), r.uniform(-2, 2), 2.85, 1, r.random() * 6, col)
        for ob in list(col.objects): ob.parent = rz
        rz.location = (cx, cy, .25); rz.rotation_euler = (math.radians(3), math.radians(-1.5), g); rz.scale = (e,) * 3
    nao(0, 0, .55, 1); nao(-62, 70, .5, .92); nao(75, 130, .6, .9)
    graba("barco", [(36, -54, 9), (24, -60, 11), (9, -63, 14)], [(3, 6, 9), (2, 6, 9.2), (0, 6, 9.4)], [44, 43, 42], 5, lejos=30000)


def conquista():
    """el centro de la ciudad antes y después de 1521: recinto mexica y primera traza española"""
    limpia(); cielo(26, 235, nubes=.7, cenit="#4F7690", horizonte="#E8D2A8", sol=4.4, color_sol="#FFDDB0"); r = random.Random(33); rejilla(34000, 520, sierra_cuenca, nieve()); rejilla(26000, 2, lambda X, Y: X * 0, agua("#2F6068", .09, .25)); tz = estuco("#C2B28E", "#9A8B69", .7, .3); tier = suelo("#8A7A50", "#6E7038", "#A08C5C", 1)
    ca, cb = coleccion("mexica"), coleccion("traza"); o = Obra(ca); e = [estuco("#E0D6BE", "#AFA182", .5, .5), estuco("#D2C5A6", "#9C8E6E", .6, .5), estuco("#C08A68", "#8A5C44", .6, .5), estuco("#B9A27C", "#86714F", .6, .5)]; recinto(o); g0 = Obra(); 
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, y = i * 62, j * 62
            if np.hypot(x, y) > 1080: continue
            g0.caja(x, y, .1, 54, 54, 1.0, tz if r.random() < .5 else tier)
            if abs(x) < 200 and abs(y) < 200: continue
            for dx in (-16, 0, 16):
                for dy in (-16, 0, 16):
                    if (dx, dy) == (0, 0) or r.random() < .22: continue
                    o.caja(x + dx, y + dy, 1.1, r.uniform(11, 15), r.uniform(11, 15), r.uniform(3, 4.6), r.choice(e))
    g0.caja(0, 0, 1, 380, 380, .3, tz); g0.cierra(); o.cierra(); o = Obra(cb); teja = estuco("#A9583A", "#7A3E28", .5, .6); m = piedra("#A79678", "#8A7A60", "#665842", 1.4, .6, .04); cal = estuco("#DCCFB4", None, .5, .4); osc = liso("#1C1410")
    o.caja(0, 0, 1.1, 420, 420, .5, estuco("#B9A57C", "#8E7A56", .7, .2))
    # iglesia mayor primitiva (1524-1532), baja y de tres naves; casas de Cortés; portales
    o.caja(-30, 72, 1.5, 62, 24, 8, cal); o.dos_aguas(-30, 72, 9.5, 62, 24, 7, teja); o.caja(-64, 72, 1.5, 8, 8, 17, m); o.tronco(-64, 72, 18.5, 9, 9, 5, teja, .4, .4); o.perfil_y([(-1.6, 0), (1.6, 0), (1.6, 3), (0, 4.6), (-1.6, 3)], 59.9, .2, osc, -30, 1.5)
    for x, y, a, b in ((118, 10, 44, 150), (-150, 40, 60, 150)):
        o.caja(x, y, 1.5, a, b, 9, m); o.caja(x, y, 10.5, a + .6, b + .6, .6, cal)
        for sx in (-1, 1):
            for sy in (-1, 1): o.caja(x + sx * (a / 2 - 3), y + sy * (b / 2 - 3), 1.5, 9, 9, 15, m); o.tronco(x + sx * (a / 2 - 3), y + sy * (b / 2 - 3), 16.5, 9.6, 9.6, .8, cal)
        for k in range(18):
            for z in (2, 6.6): o.caja(x - np.sign(x) * (a / 2 + .05), y - b / 2 + 9 + k * (b - 18) / 17, z, .2, 1.8, 2.8, osc)
        o.caja(x, y, 10.6, a * .5, b * .7, .2, osc)
    for k in range(4): o.tronco(70, 120, 1.5 + k * 3.2, 60 - k * 11, 60 - k * 11, 3.2, roca("#8A7A64", "#5E5140"), 55 - k * 11, 54 - k * 11)  # restos del Templo Mayor en demolición
    for k in range(260): a = r.random() * 6.3; d = r.uniform(20, 48); o.caja(70 + d * math.cos(a), 120 + d * math.sin(a), 1.5, r.uniform(1, 2.6), r.uniform(1, 2.6), r.uniform(.5, 1.6), roca("#8A7A64", "#5E5140"), g=r.random() * 3)
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, y = i * 92 + 10, j * 74
            if (abs(x) < 185 and abs(y) < 165) or np.hypot(x, y) > 900: continue
            o.caja(x, y, 1, 80, 62, .4, estuco("#A9946C", "#7E6B49", .7, .3))
            for k in range(4):
                sx, sy = ((-1, 0), (1, 0), (0, -1), (0, 1))[k]; a, b = (15, 60) if sx else (78, 13)
                if r.random() < .1: continue
                h = r.uniform(5, 8.4); X, Y = x + sx * 32, y + sy * 24; o.caja(X, Y, 1.4, a, b, h, r.choice(e[:2] + [cal])); 
                if r.random() < .3: o.dos_aguas(X, Y, 1.4 + h, a, b, 3.4, teja) if a > b else o.dos_aguas(X, Y, 1.4 + h, b, a, 3.4, teja, pi / 2)
                else: o.caja(X, Y, 1.4 + h, a - 1.6, b - 1.6, .1, tz)
    for x, y in ((-560, -70), (330, -480), (-330, 520), (520, 420)): o.caja(x, y, 1.4, 62, 17, 14, m); o.caja(x - 26, y, 1.4, 9, 9, 21, m); o.caja(x + 20, y + 30, 1.4, 44, 40, 7, cal)
    for k in range(46): a = r.random() * 6.3; X, Y = r.uniform(-100, 85), r.uniform(-110, 50); o.caja(X, Y, 1.6, 3.4, 2.6, 2.1, r.choice(e)); o.tronco(X, Y, 3.7, 4.2, 3.4, 1, paja(), 1.5, .4)
    o.cierra(); gente(170, rect(-110, 90, -130, 55), CLARO + ["#8E6B45"], 7, cb, lambda x, y: 1.6, ropas=("tunica", "tunica", "traje")); bosque(300, anillo(330, 1050), ("cipres", "fronda"), lambda x, y: .8, (.8, 1.6), 5)
    gente(200, rect(-150, 28, -150, 150, ((-40, 0, 44, 44), (-40, 95, 40, 40), (-40, -95, 40, 40), (-90, 0, 60, 24))), sem=7, z=lambda x, y: 2.2, tocados=.15, col=ca)
    graba("conquista", [(-330, -420, 210), (-280, -420, 185), (-215, -400, 160)], [(20, 20, 0), (18, 25, 0), (15, 25, 0)], [44, 43, 43], 4, {"a": ["mexica"], "b": ["traza"]})


def convento():
    limpia(); cielo(38, 215, nubes=.65, cenit="#4C80AC", horizonte="#E6DEC8", sol=4.5); r = random.Random(34); f = cerros(330, 420, 520, 5); rejilla(6000, 420, lambda X, Y: f(X, Y) + 900 * np.exp(-(np.hypot(X + 700, Y - 2700) / 520) ** 1.2), suelo("#8B7D4C", "#66702F", "#A8955E", .6)); o = Obra(); m = piedra("#B49C7C", "#957E60", "#6E5C44", 1.1, .5, .04); c = estuco("#DCCBA8", "#A8916A", .6, .5); osc = liso("#17110D"); cor = piedra("#A78A6C", "#8E7256", "#6E5842", 1.2, .55, .03)
    o.caja(0, -20, 0, 104, 110, .3, estuco("#B7A078", "#8A7650", .8, .35)); [o.caja(x, y, .3, a, b, .12, estuco("#CDBB96", None, .6, .6)) for x, y, a, b in ((-6, -24, 5, 108), (0, -22, 100, 4))]
    def almenas(x0, y0, x1, y1, z, t=1.2):
        L = math.hypot(x1 - x0, y1 - y0); n = int(L / (t * 2)); g = math.atan2(y1 - y0, x1 - x0)
        for i in range(n): u = (i + .5) / n; o.tronco(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z, t, .7, 1.0, m, g=g); o.tronco(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z + 1, t, .7, .6, m, .1, .1, g=g)
    for (x0, y0, x1, y1) in ((-52, -75, -7, -75), (7, -75, 52, -75), (-52, -75, -52, 34), (52, -75, 52, 34)): L = math.hypot(x1 - x0, y1 - y0); g = math.atan2(y1 - y0, x1 - x0); o.caja((x0 + x1) / 2, (y0 + y1) / 2, 0, L, 1, 4, m, g=g); almenas(x0, y0, x1, y1, 4)
    for s in (-3.5, 3.5): o.arco(s, -75, 0, 4.6, 7, 7, 1.8, cor)
    almenas(-7, -75, 7, -75, 7)
    # templo de una nave con contrafuertes
    o.caja(-6, 62, 0, 17, 56, 19, m); almenas(-14.5, 34, 2.5, 34, 19, 1.4); almenas(-14.5, 34, -14.5, 90, 19, 1.4); almenas(2.5, 34, 2.5, 90, 19, 1.4)
    for s in (-1, 1):
        for q in range(4): o.tronco(-6 + s * 9.7, 38 + q * 16, 0, 3, 3, 17, m, 1.6, 2.4)
        o.tronco(-6 + s * 9.6, 33.4, 0, 3.6, 3.6, 21, m, 2.6, 2.6); o.tronco(-6 + s * 9.6, 33.4, 21, 2.8, 2.8, 2.2, m, .1, .1)
    o.arco(-6, 33.7, 0, 4, 8.6, 9, 1.0, cor); o.caja(-6, 33.6, 0, 4, .8, 7.6, osc); o.caja(-6, 33.4, 8.6, 10, .8, .6, cor); o.arco(-6, 33.7, 11, 2.6, 4.6, 5.2, .9, cor); o.caja(-6, 33.6, 11, 2.6, .8, 4, osc)
    for s in (-1, 1): o.cil(-6 + s * 3.5, 33, 0, .35, 8.6, cor, n=12); follaje(o, -6 + s * 3.4, 33.1, 9.4, 1.6, 5.2, cor, r, 40, .14)
    # convento bajo con portería de arcos y claustro
    for x, y, a, b in ((26, 46, 46, 9), (26, 84, 46, 9), (7, 65, 8, 30), (45, 65, 8, 30)): o.caja(x, y, 0, a, b, 9, c); o.caja(x, y, 9, a + .4, b + .4, .5, cor)
    for k in range(5): o.arco(10 + k * 6, 40.6, 0, 4, 5.4, 6, 1.2, cor)
    o.caja(22, 43, 5.4, 30.6, 5, .5, cor); o.caja(24, 46, 0, 28, 6, .2, c)
    for k in range(9): o.caja(8 + k * 4.6, 41.4, 6.6, 1, .2, 1.4, osc)
    # capillas posas en las esquinas del atrio y cruz al centro
    for x, y, g in ((-46, -69, 0), (46, -69, pi / 2), (46, 27, pi), (-46, 27, -pi / 2)):
        o.caja(x, y, 0, 6.4, 6.4, 5.6, m); o.caja(x, y, 5.6, 7, 7, .5, cor); o.tronco(x, y, 6.1, 6.4, 6.4, 4.2, m, .5, .5); o.caja(x, y, 10.2, .2, .2, 1.4, cor)
        for q in (0, 1): ca, sa = math.cos(g + q * pi / 2), math.sin(g + q * pi / 2); gg = g + q * pi / 2; o.arco(0, -(-3.3), 0, 2.8, 4.3, 5, .4, cor, gg, cx=x, cy=y); o.perfil_y([(-1.4, 0), (1.4, 0)] + [(1.4 * math.cos(pi * i / 10), 2.4 + 1.4 * math.sin(pi * i / 10)) for i in range(11)], 3.25, .1, osc, 0, 0, gg, x, y)
    for k in range(3): o.caja(0, -22, .3 + k * .5, 6 - k * 1.6, 6 - k * 1.6, .5, m)
    o.caja(0, -22, 1.8, .55, .5, 5, cor); o.caja(0, -22, 5, 2.8, .5, .55, cor); o.esfera(0, -22.3, 5.25, .34, cor, n=12, m=8); follaje(o, 0, -22.26, 2, .4, 2.6, cor, r, 24, .1)
    for k in range(70):
        x, y = r.uniform(-260, 260), r.uniform(-260, 200)
        if abs(x) < 62 and -92 < y < 108: continue
        a = r.random() * 3; o.caja(x, y, 0, 6.5, 4.6, 2.7, estuco("#A98A60", "#74583A", .6, 1), g=a); o.techo(x, y, 2.7, 6.5, 4.6, 2.8, paja(), a)
    # obra: andamio y sillares
    ma = madera(); 
    for i in range(5):
        for j in range(2):
            o.tubo((-17.5 - j * 2.2, 42 + i * 4, 0), (-17.5 - j * 2.2, 42 + i * 4, 15), .09, ma, n=6)
        for z in (4, 8, 12): o.tubo((-17, 42 + i * 4, z), (-20.4, 42 + i * 4, z), .07, ma, n=5)
    for z in (4, 8, 12): o.caja(-18.6, 50, z, 2.4, 17, .12, ma)
    for k in range(34): o.caja(-26 + r.uniform(-4, 4), 36 + r.uniform(-7, 8), 0, 1.1, .7, .6, m, g=r.random() * 3)
    o.cierra(); gente(24, rect(-31, -20, 27, 46), CLARO, 4, z=lambda x, y: .1); gente(9, rect(-20, -17.4, 42, 58), CLARO, 5, z=lambda x, y: r.choice([4.1, 8.1, 12.1]))
    gente(120, rect(-44, 44, -64, 26, ((0, -22, 8, 8),)), CLARO + ["#B5563A", "#C89A4A"], 6, z=lambda x, y: .3)
    for x, y in ((-3, -14), (4, -15), (-7, 24), (16, 34), (-4, 22)): pon(figura("#6E5A45", "pie", None, "#B98A68", "#6E5A45", 1, False, "falda"), x, y, .3, 1.04, r.random() * 6)
    bosque(420, lambda q: (lambda x, y: (x, y) if not (abs(x) < 60 and -90 < y < 106) else None)(q.uniform(-500, 500), q.uniform(-300, 800)), ("fronda", "cipres", "maguey", "nopal"), f, (.9, 1.8), 4)
    bosque(26, lambda q: (lambda x, y: (x, y) if abs(x) > 14 and abs(y + 22) > 8 else None)(q.uniform(-42, 42), q.uniform(-64, 22)), ("fronda", "cipres"), esc=(1, 1.7), sem=8); graba("convento", [(-52, -84, 30), (-34, -84, 24), (-15, -78, 19)], [(-2, 20, 4), (-2, 22, 5), (-2, 24, 6)], [44, 43, 42], 4)


def mina():
    """corte de una mina de plata: tiro con malacate, galerías y veta"""
    limpia(); cielo(30, 205, nubes=.6, fuerza=.13, sol=3.6, cenit="#5B7E9C", horizonte="#E6D3B2"); r = random.Random(35); o = Obra(); m = Mat("corte"); a = m.ruido(.35, 9, rug=.7); col = m.rampa(a, [(.3, "#3A3029"), (.5, "#6A5745"), (.7, "#8A745A")])
    w = m.nodo("ShaderNodeTexWave", {"Scale": .06, "Distortion": 5., "Detail": 4., "Detail Scale": 1.2}, bands_direction="DIAGONAL"); m.une(m.pos((1, 0, .8)), w.inputs["Vector"]); v = m.rampa(w.outputs["Fac"], [(.978, (0, 0, 0, 1)), (.996, (.8, .8, .8, 1))]); k = m.mezcla(col, "#B9BEC4", v); m.color(k).relieve(m.ruido(1.6, 10, rug=.75), 1.0, .3).pon(rug=.75); m.une(v, m.b.inputs["Metallic"]); roc = m.m
    R = 60; gal = [(-8, -13, -1.6, 2.6), (1.6, 11, -9, 2.8), (-13, -1.6, -13.5, 2.8), (1.6, 9, -19, 3.0), (-10, -1.6, -23.5, 3.0)]; gal = [(-11, -1.6, -6, 2.6)] + gal[1:]
    # frente del macizo: rectángulos alrededor del tiro (|x|<1.6) y de cada galería
    zs = sorted({0., -34.} | {g[2] for g in gal} | {g[2] + g[3] for g in gal})
    for s in (-1, 1):
        for z0, z1 in zip(zs[:-1], zs[1:]):
            zc = (z0 + z1) / 2; h = [g for g in gal if g[2] <= zc < g[2] + g[3] and (g[0] > 0) == (s > 0)]; ini = 1.6 if not h else max(abs(h[0][0]), abs(h[0][1])); x0, x1 = s * ini, s * R; n = 60
            vs = []; 
            for i in range(n + 1): u = i / n; x = x0 + (x1 - x0) * u; vs += [(x, .0, z0), (x, .0, z1)]
            o.malla(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], roc)
    o.malla([(-R, 0, -34), (R, 0, -34), (R, 0, -60), (-R, 0, -60)], [(0, 1, 2, 3)], roc)
    D = 4.2
    def tubo_rect(x0, x1, z0, z1):
        n, k = 26, 10; vs = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            for j in range(k + 1): a = pi * j / k; yy = D * math.sin(a) ** .7 * (1 + .12 * math.sin(i * 1.7 + j)); zz = (z0 + z1) / 2 - (z1 - z0) / 2 * math.cos(a) * (1 + .08 * math.sin(i * 2.3 + j * 1.3)); vs.append((x, yy, zz))
        o.malla(vs, [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n) for j in range(k)], roc, True)
    for g in gal: tubo_rect(g[0], g[1], g[2], g[2] + g[3])
    for g in gal: ex = g[0] if g[0] < 0 else g[1]; o.malla([(ex, 0, g[2]), (ex, D, g[2]), (ex, D, g[2] + g[3]), (ex, 0, g[2] + g[3])], [(0, 1, 2, 3)], roc)
    n = 40; vs = []
    for i in range(n + 1):
        z = -34 * i / n
        for j in range(9): a = pi * j / 8; vs.append((1.6 * math.cos(a) * (1 + .05 * math.sin(i * 3 + j)), 2.4 * math.sin(a), z))
    o.malla(vs, [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(n) for j in range(8)], roc, True)
    ma = madera("#7A5634", "#3E2815")
    for q in range(7): z0 = -1 - q * 4.7; s = -1 if q % 2 else 1; o.tubo((s * .9, .9, z0 - 4.7), (-s * .4, 1.2, z0), .14, ma); [o.caja(s * .9 + (-s * 1.3) * t / 9, .9 + .3 * t / 9 - .12, z0 - 4.7 + 4.7 * t / 9, .36, .16, .08, ma) for t in range(10)]
    for g in gal:
        nn = int(abs(g[1] - g[0]) / 2.6)
        for i in range(nn): x = min(g[0], g[1]) + 1 + i * 2.6; o.tubo((x, .35, g[2]), (x, .35, g[2] + g[3] - .2), .13, ma); o.tubo((x, 3.0, g[2]), (x, 3.0, g[2] + g[3] - .2), .13, ma); o.tubo((x, .2, g[2] + g[3] - .25), (x, 3.2, g[2] + g[3] - .25), .14, ma)
    cu = liso("#2A1D12"); o.tubo((.5, .4, 6), (.5, .4, -22.6), .035, cu, n=5); o.giro(.5, .4, -23.4, [(.25, 0), (.42, .3), (.38, .85)], estuco("#8C6A45", None, .5, 3), 14)
    # superficie: malacate, galera, molinos y cerros
    sf = suelo("#93805A", "#6E6A3A", "#AA9264", 3); o.malla([(-R, 0, 0), (-1.6, 0, 0), (-1.6, 120, 0), (-R, 120, 0)], [(0, 1, 2, 3)], sf); o.malla([(1.6, 0, 0), (R, 0, 0), (R, 120, 0), (1.6, 120, 0)], [(0, 1, 2, 3)], sf); o.malla([(-1.7, 2.4, 0), (1.7, 2.4, 0), (1.7, 120, 0), (-1.7, 120, 0)], [(0, 1, 2, 3)], sf)
    for s in (-1, 1): o.tubo((s * 1.9, .3, 0), (s * .3, .5, 6.2), .16, ma); o.tubo((s * 1.9, 2.6, 0), (s * .3, .5, 6.2), .16, ma)
    o.cil(9, 9, 0, .3, 5.4, ma); o.cil(9, 9, 2.6, 2.2, 1.5, ma, n=24); o.tubo((4.6, 9, 1.4), (13.4, 9, 1.4), .13, ma); o.tubo((9, 4.6, 1.4), (9, 13.4, 1.4), .13, ma); o.giro(9, 9, 4.6, [(7, 0), (.1, 4)], paja(), 24)
    for k in range(10): a = 2 * pi * k / 10; o.cil(9 + 6.5 * math.cos(a), 9 + 6.5 * math.sin(a), 0, .16, 4.6, ma, n=8)
    o.tubo((.5, .4, 6), (7.4, 8.4, 3.4), .035, cu, n=5); e = estuco("#D3BE94", None, .6, .6)
    for x, y, a, b, h in ((-14, 14, 14, 8, 5), (-28, 24, 12, 10, 6), (24, 26, 18, 9, 6), (-6, 32, 16, 8, 5)): o.caja(x, y, 0, a, b, h, e); o.dos_aguas(x, y, h, a, b, 2.6, estuco("#A9583A", "#7A3E28", .5, .6)); [o.caja(x - a / 2 + 2 + q * 3, y - b / 2 - .03, .8, 1.1, .1, 2, liso("#1C1410")) for q in range(int(a / 3) - 0) if x - a / 2 + 2 + q * 3 < x + a / 2 - 1]
    o.cierra(); rejilla(1600, 260, lambda X, Y: np.where(Y < 60, -80, np.clip((Y - 60) / 260, 0, 1) * 260 * ruido2(X / 170 + 3, Y / 170, 6) - 2), suelo("#8A7450", "#6E6238", "#A08A62", 1)); bosque(40, lambda q: (q.uniform(-50, 50), q.uniform(16, 90)), ("organo", "nopal", "seco", "maguey"), esc=(.8, 1.5))
    for g in gal:
        for k in range(4):
            x = min(g[0], g[1]) + 1.2 + (abs(g[1] - g[0]) - 2) * (k + r.random() * .6) / 4; pon(figura(r.choice(["#C9B48C", "#A98A60", "#8C6A45"]), r.choice(["pie", "carga", "anda"]), sem=k % 3), x, r.uniform(.6, 1.5), g[2] + .02, .98, r.choice([pi / 2, -pi / 2]) + r.uniform(-.5, .5))
        xm = (g[0] + g[1]) / 2
        for q in (-.28, .28): foco((xm + q * abs(g[1] - g[0]), .5, g[2] + 1.9), None, 75, "#FFAF5C", .12, "POINT")
    foco((0, .6, -2), None, 45, "#FFE3BC", .5, "POINT"); foco((0, -16, -8), (0, 0, -14), 900, "#E8D9C6", 9)
    for k in range(5): pon(figura("#C9B48C", "anda", sem=k % 3, sombrero=True), r.uniform(-7, 7), r.uniform(3, 7), 0, 1, r.random() * 6)
    graba("mina", [(-4, -24, 5), (-1, -20, -6), (2, -17, -17)], [(0, 0, 1), (0, .5, -8.5), (1, .5, -18.4)], [46, 45, 45], 6, luces=5)


def plaza_pueblo():
    """plaza de un pueblo de indios en la segunda mitad del siglo XVI"""
    limpia(); cielo(42, 200, nubes=.6, cenit="#4C80AC", horizonte="#E6DEC8", sol=4.5); r = random.Random(36); f = cerros(420, 380, 520, 9); rejilla(6000, 400, f, suelo("#8B7D4C", "#66702F", "#A8955E", .6)); o = Obra(); m = piedra("#B49C7C", "#957E60", "#6E5C44", 1.1, .5, .04); c = estuco("#E0D3B6", "#A8916A", .55, .5); osc = liso("#17110D"); cor = estuco("#B5785A", None, .5, .6); te = estuco("#A9583A", "#7A3E28", .5, .6); ma = madera()
    o.caja(0, 0, 0, 92, 84, .25, estuco("#B8A67C", "#8A7A52", .8, .2))
    o.caja(0, 66, 0, 18, 42, 13, c); o.arco(0, 44.6, 0, 3.6, 7, 8, .9, cor); o.caja(0, 44.7, 0, 3.6, .8, 6.2, osc); o.caja(0, 44.5, 9, 2, .6, 2.4, osc); o.perfil_y([(-9.2, 0), (9.2, 0), (9.2, 1), (5, 2.2), (3.6, 5.4), (-3.6, 5.4), (-5, 2.2), (-9.2, 1)], 45, 1, c, 0, 13); 
    for q in (-1.6, 1.6): o.caja(q, 44.4, 14.2, 1.3, .2, 2.4, osc)
    o.caja(-14, 48, 0, 8, 8, 17, c); o.caja(-14, 48, 17, 8.6, 8.6, .6, cor); [o.caja(-14 + sx * 3, 48 + sy * 3, 17.6, 1.6, 1.6, 4.4, c) for sx in (-1, 1) for sy in (-1, 1)]; o.caja(-14, 48, 22, 8.4, 8.4, .6, cor); o.tronco(-14, 48, 22.6, 7.6, 7.6, 4.6, te, .4, .4)
    # casas reales y caja de comunidad con portal
    o.caja(-56, 0, 0, 14, 66, 6.4, c); o.caja(-56, 0, 6.4, 15, 67, .5, cor); [o.arco(0, 0, 0, 3.4, 5, 5.2, .9, cor, pi / 2, cx=-46, cy=-30 + k * 5.2) for k in range(13)]; o.caja(-47.6, 1, 5, 4.4, 68, .4, te)
    for x, y, a, b, g in ((58, -20, 14, 40, 0), (58, 26, 14, 34, 0), (-26, -56, 34, 12, 0), (22, -56, 40, 12, 0), (40, 62, 26, 14, 0), (-42, 62, 26, 14, 0)):
        o.caja(x, y, 0, a, b, 4.4, r.choice([c, estuco("#C98E6A", None, .6, .6)])); (o.dos_aguas(x, y, 4.4, a, b, 2.6, te) if a > b else o.dos_aguas(x, y, 4.4, b, a, 2.6, te, pi / 2))
    for i in range(-5, 6):
        for j in range(-5, 6):
            if abs(i) < 2 and abs(j) < 2: continue
            for k in range(3): x, y = i * 58 + r.uniform(-18, 18), j * 56 + r.uniform(-16, 16); g = r.choice([0, pi / 2]); o.caja(x, y, 0, 7.5, 5, 2.8, estuco(r.choice(["#B99A6E", "#D3BE94", "#A98A60"]), None, .6, 1), g=g); o.techo(x, y, 2.8, 7.5, 5, 2.8, paja(), g)
    o.cil(0, -4, 0, 4, .8, m, n=28); o.cil(0, -4, .8, 3.5, .1, agua(), n=28); o.cil(0, -4, 0, .6, 2.4, m, n=16)
    telas = [estuco(q, None, .4, 3) for q in ("#E3D8BC", "#D8C49A", "#B5674A", "#C9A25A")]; ces = paja("#B79A5C", "#7A6234", 3); bar = [liso(q, .7, var=.4) for q in ("#A6522C", "#7E3A22", "#C08A55")]; fru = [liso(q, .7, var=.2) for q in ("#C2402A", "#C9832E", "#6E8C34", "#D2B04A", "#E0D3AE")]
    for i in range(-4, 5):
        for j in range(-6, 6):
            x, y = i * 8, j * 5.6 - 2
            if abs(x) < 7 or r.random() < .25: continue
            o.caja(x, y, .26, 3.4, 2.4, .05, ces)
            if r.random() < .6: [o.tubo((x + sx * 1.6, y + sy * 1.2, 0), (x + sx * 1.6, y + sy * 1.2, 2.3), .05, ma, n=5) for sx in (-1, 1) for sy in (-1, 1)]; o.tronco(x, y, 2.3, 4, 3, .12, r.choice(telas))
            for k in range(9):
                px, py = x + r.uniform(-1.4, 1.4), y + r.uniform(-1, .6)
                if (i + j) % 2: s = r.uniform(.7, 1.3); o.giro(px, py, .3, [(.1 * s, 0), (.24 * s, .14 * s), (.25 * s, .3 * s), (.13 * s, .44 * s), (.17 * s, .5 * s)], r.choice(bar), 12)
                else: o.giro(px, py, .3, [(.22, 0), (.33, .22)], ces, 12); o.esfera(px, py, .5, .22, r.choice(fru), 1, 1, .5, 9, 6)
            pon(figura(r.choice(CLARO), "sienta", sem=r.randrange(4)), x + r.uniform(-.7, .7), y + .8, .3, 1, r.uniform(-.4, .4))
    o.cierra(); gente(130, rect(-40, 44, -42, 38, ((0, -4, 10, 10),)), CLARO + ["#B5563A", "#C89A4A", "#8E6B45"], 6, z=lambda x, y: .25, sombrero=.12); gente(14, rect(-44, 40, -42, 38), OSC, 9, z=lambda x, y: .25, piel="#B98A68", ropas=("traje",), sombrero=.4)
    bosque(380, lambda q: (lambda x, y: (x, y) if max(abs(x), abs(y)) > 72 else None)(q.uniform(-420, 420), q.uniform(-300, 600)), ("fronda", "cipres", "maguey", "nopal"), f, (.9, 1.7), 4)
    graba("plaza_pueblo", [(34, -62, 25), (24, -61, 21), (12, -58, 17)], [(-3, 12, 3), (-3, 14, 4), (-2, 17, 5)], [46, 45, 44], 4)


def fachada():
    limpia(); cielo(48, 200, nubes=.6, cenit="#3F78AC", horizonte="#DCDCD0", sol=4.6); r = random.Random(37); ca, cb = coleccion("solar"), coleccion("templo"); rejilla(1600, 60, lambda X, Y: X * 0 - .05, estuco("#A8977A", "#7E6F54", .7, .3)); o = Obra(ca); o.caja(0, -8, 0, 46, 26, .6, estuco("#B8A78A", None, .6, .4)); 
    for k in range(5): o.caja(0, -21.5 - k * .5, 0, 40 + k, 1 + k, .6 - k * .12, estuco("#B8A78A", None, .6, .4))
    for i in range(-6, 7):
        if abs(i) < 2: continue
        casona(o, i * 17, 16 + abs(i) * 2, 15, 22, r.uniform(8, 11), r)
    o.cierra(); c = piedra("#C59A7C", "#B08466", "#8E6A50", 1.3, .6, .025); orn = estuco("#CBA484", "#8E6A50", .5, 1.4); osc = liso("#140E0B"); az = piedra("#2F6A8A", "#D6B04A", "#E8DFC8", .5, .5, .05, .35); o = Obra(cb)
    o.caja(0, 27, .6, 22, 50, 19, c); o.caja(0, 40, .6, 34, 13, 19, c); cupula(o, 0, 40, 19.6, 7, az, orn, .9); z = portada(o, 0, 0, .6, 13.5, [10.5, 9.5], orn, osc, r, "salomonica", 1, orn=1.6, prof=1.4); remate(o, 0, .4, z, 12, 6.4, orn, r, osc)
    for s in (-1, 1): torre(o, s * 10.7, 2.2, .6, 8.2, 20, c, orn, 2, 8.6, az)
    for s in (-1, 1):
        for zz in (6, 13): o.perfil_y([(.9 * math.cos(2 * pi * i / 16), 1.3 * math.sin(2 * pi * i / 16)) for i in range(16)], -1.95, .1, osc, s * 10.7, zz); follaje(o, s * 10.7, -1.95, zz - 1.8, 2.8, 3.8, orn, r, 40, .16)
    o.cierra(); gente(34, rect(-18, 18, -34, -22), CLARO + OSC, 5, sombrero=.3, ropas=("traje", "falda", "tunica")); gente(6, rect(-14, 14, -19, -8), CLARO + OSC, 8, z=lambda x, y: .6, sombrero=.3, ropas=("traje", "falda"))
    graba("fachada", [(-15, -47, 6), (-9, -50, 10), (-2, -52, 15)], [(0, 0, 15), (0, 0, 17), (0, 0, 18.5)], [46, 47, 48], 5, {"a": ["solar"], "b": ["solar", "templo"]})


def retablo():
    limpia(); cielo(0, 0, nubes=0, sol=0, fuerza=.003, cenit="#3A2A1C", horizonte="#1A120C"); r = random.Random(38); o = Obra(); oro = metal("#D9A441", .34, 1.5); osc = liso("#3A1712", .8); cu = estuco("#4A2A20", "#1E1512", .7, 1.6, .4); p = estuco("#CDBB98", None, .6, .4)
    z = portada(o, 0, 0, 1.6, 12.5, [5.2, 5.0, 4.0], oro, osc, r, "estipite", 2, False, cu, .9, 2.2); remate(o, 0, .2, z, 9.6, 4, oro, r, osc); o.caja(0, .6, 0, 13.4, 1.8, 1.6, estuco("#6A4632", None, .5, 1)); o.caja(0, -2.2, 0, 4.4, 1.6, 1.25, oro); o.caja(0, -2.2, 1.25, 4.8, 1.9, .12, estuco("#EFE6D2", None, .2, 2)); o.caja(0, -1.0, 1.6, 1.5, 1.0, 1.7, oro); nicho(o, 0, -1.55, 1.8, .8, 1.3, oro, osc, False); o.giro(0, -1.0, 3.3, [(.8, 0), (.6, .4), (.1, .8)], oro, 16)
    for k in range(3): o.caja(0, -3.4 - k * .5, 0, 9 + k, 5 - k * .3, .45 - k * .15, p)
    o.caja(0, 3, 0, 26, 1, 26, p); piso = estuco("#7E6048", "#3E2C20", .6, 1, .35); o.caja(0, -20, -.4, 26, 50, .4, piso)
    for s in (-1, 1):
        o.caja(s * 8.6, -20, 0, 1, 50, 18, p)
        for q in range(5): yy = -4 - q * 6.4; o.caja(s * 7.9, yy, 0, 1.2, 1.4, 14, p); cornisa(o, s * 7.9, yy, 14, 1.2, 1.6, 1.0, oro)
        for q in range(2): portada(o, 0, 0, 0, 1, [], oro, osc, r) if False else None
    vs = []; n = 24
    for i in range(41):
        for j in range(n + 1): a = pi * j / n; vs.append((8.2 * math.cos(a), 3 - i * 1.2, 15 + 8.2 * math.sin(a)))
    o.malla(vs, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(40) for j in range(n)], p, True)
    for q in range(5):
        for j in range(n): a, b = pi * j / n, pi * (j + 1) / n; o.tubo((8.0 * math.cos(a), -4 - q * 6.4, 15 + 8 * math.sin(a)), (8.0 * math.cos(b), -4 - q * 6.4, 15 + 8 * math.sin(b)), .34, oro, n=6)
    ll = luz("#FFC46A", 30); ce = estuco("#EFE6D2", None, .2, 3)
    for x in (-1.9, -1.4, 1.4, 1.9): o.cil(x, -2.3, 1.37, .06, .55, ce, n=10); o.giro(x, -2.3, 1.94, [(.02, 0), (.045, .06), (.005, .2)], ll, 8)
    for s in (-1, 1):
        for q in range(3): x, y = s * (3.2 + q * .7), -3.2 - q * .3; o.cil(x, y, .45, .1, 1.3, oro, n=10); o.cil(x, y, 1.75, .07, .6, ce, n=10); o.giro(x, y, 2.38, [(.02, 0), (.05, .07), (.005, .24)], ll, 8)
    for q in range(5):
        for s in (-1, 1): o.caja(s * 3.6, -12 - q * 1.5, .0, 4.6, .4, .95, madera()); o.caja(s * 3.6, -12 - q * 1.5 + .25, .45, 4.6, .5, .08, madera())
    o.cierra(); gente(9, rect(-6, 6, -20, -10), CLARO + OSC, 5, ropas=("falda", "traje"), mira=(0, 0)); pon(figura("#3A2C24", "pie", None, "#B98A68", "#3A2C24", 1, False, "falda"), .8, -4.6, .45, 1.04, pi)
    foco((0, -4.4, 2.6), None, 70, "#FFB45C", .5, "POINT"); foco((-7, -11, 17), (0, 0, 9), 1700, "#FFE6C2", 1.4); foco((7, -10, 7), (0, 0, 8), 260, "#FFC98A", 1.2); foco((3, -26, 15), (0, -4, 6), 300, "#CFE0F0", 1.5)
    graba("retablo", [(-3.2, -15.5, 2.6), (-2, -14, 5.6), (1.6, -13, 9.4)], [(0, 0, 5.2), (0, 0, 7.4), (0, 0, 10.4)], [48, 48, 48], 5, luces=5, spp=18)


def moneda():
    """real de a ocho columnario (1732-1772): dos mundos coronados entre columnas"""
    limpia(); cielo(0, 0, nubes=.55, sol=0, fuerza=.16, cenit="#8A97A6", horizonte="#5A5046"); o = Obra(); pl = metal("#C9CCCF", .26, 2); pl2 = metal("#A7AAAD", .38, 2); ser = FU / "cormorant-garamond-latin-700-normal.ttf"; ser = ser if ser.exists() else None
    def pieza(cx, cy, cz_, det):
        o.cil(cx, cy, cz_, 1.96, .22, pl2, n=128); o.giro(cx, cy, cz_ + .22, [(1.96, 0), (1.95, .05), (1.86, .05), (1.84, 0)], pl, 128)
        for k in range(120): a = 2 * pi * k / 120; o.esfera(cx + 1.88 * math.cos(a), cy + 1.88 * math.sin(a), cz_ + .26, .028, pl, n=6, m=4)
        if not det: return
        z = cz_ + .22; T = lambda x, y: (cx + x, cy + y)
        for s in (-1, 1):  # columnas de Hércules
            x, y = T(s * .98, 0); o.caja(x, y - .52, z, .34, .1, .06, pl); o.caja(x, y - .0, z, .19, .95, .075, pl); o.caja(x, y + .5, z, .3, .08, .07, pl); o.caja(x, y + .56, z, .36, .05, .07, pl)
            for q in range(5): px, py = T(s * .98 + (q - 2) * .07, .66 + .04 * (1 - abs(q - 2))); o.esfera(px, py, z + .03, .045, pl, n=8, m=5)
            for q in range(14): u = q / 13; a = u * 3.2 * pi; px, py = T(s * .98 + .15 * math.sin(a), -.36 + .75 * u); o.esfera(px, py, z + .07, .04, pl, n=7, m=5)
        for s in (-1, 1):  # hemisferios
            x, y = T(s * .27, -.02); o.esfera(x, y, z - .02, .44, pl, 1, 1, .28, 40, 12)
            for q in range(3): b = .16 + q * .12; [o.esfera(x + b * math.cos(2 * pi * k / 30), y + .43 * math.sin(2 * pi * k / 30) * .98, z - .02 + .125 * math.sqrt(max(0, 1 - (b * math.cos(2 * pi * k / 30) / .44) ** 2 - (math.sin(2 * pi * k / 30) * .95) ** 2)) , .012, pl2, n=5, m=3) for k in range(30)]
        x, y = T(0, .62)
        for q in range(9): a = pi * q / 8; o.tubo((x - .3 + .6 * q / 8, y - .06, z + .03), (x + .34 * math.cos(pi - a), y + .1 + .16 * math.sin(a), z + .05), .03, pl, n=6); o.esfera(x + .34 * math.cos(pi - a), y + .12 + .16 * math.sin(a), z + .05, .04, pl, n=8, m=5)
        o.caja(x, y - .08, z, .66, .08, .08, pl); o.caja(x, y + .34, z, .04, .16, .06, pl); o.caja(x, y + .36, z, .12, .04, .06, pl)
        for f in range(4):
            for q in range(34): u = q / 33 * 2 - 1; px, py = T(u * (1.28 - f * .13), -.62 - f * .11 + .035 * math.sin(u * 17 + f)); o.esfera(px, py, z + .02, .045, pl, 1.4, .8, .9, 7, 5)
        let = "· VTRAQUE · VNUM · M · 1761 · M · M ·"; L = len(let)
        for k, ch in enumerate(let): a = pi * 1.30 - 2 * pi * .90 * k / (L - 1) - .0; texto(ch, cx + 1.56 * math.cos(a), cy + 1.56 * math.sin(a), z, .3, pl, a - pi / 2, 0, .05, ser)
    r = random.Random(4); base = estuco("#3A2A1E", "#1C130C", .6, 1.4, .55); o.caja(0, 0, -.4, 40, 40, .4, madera("#4A2E1A", "#1E1109", .8, .4)); pieza(0, 0, .0, True)
    o.cierra(); o = Obra()
    for k in range(26):
        a = r.random() * 6.3; d = r.uniform(4.4, 9); x, y = d * math.cos(a), d * math.sin(a)
        for q in range(r.choice([1, 1, 2, 3, 5])): o.cil(x + r.uniform(-.12, .12), y + r.uniform(-.12, .12), q * .24, 1.96, .22, pl2, n=72); o.cil(x, y, q * .24 + .22, 1.8, .012, pl, n=72)
    o.cierra(); foco((-5, 4, 4), (0, 0, 0), 420, "#FFE0B0", .8); foco((6, 1, 2.2), (0, 0, 0), 260, "#A9CBEF", 1.2); foco((0, -7, 5), (0, 0, 0), 160, "#FFF2DC", 2)
    graba("moneda", [(-3.6, -6.6, 5.2), (-1.0, -6.4, 6.2), (2.2, -5.4, 7.2)], [(0, .1, 0), (0, .1, 0), (0, .15, 0)], [36, 35, 33], 5, spp=20, luces=5)


if __name__ == "__main__":
    for e in sys.argv[1:]: globals()[e]()
