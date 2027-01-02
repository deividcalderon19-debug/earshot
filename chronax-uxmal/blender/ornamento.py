"""Piezas del mosaico puuc: grecas, celosías, mascarones narigudos, columnillas y molduras.

Cada función agrega bloques a un acumulador `Bloques`. El plano de la fachada es local:
x = ancho, z = alto, y = saliente (negativo hacia el espectador). M la coloca en el edificio.
"""
import numpy as np
from comun import Bloques, Matrix, Vector


def celosia(B, x0, x1, z0, z1, M=None, lado=.42, sal=.16, y=0.0):
    """Celosía: filas de piedras en X con borde dentado que dibujan rombos."""
    nx, nz = max(1, round((x1 - x0) / lado)), max(1, round((z1 - z0) / lado)); dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    g = .30
    for i in range(nx):
        for j in range(nz):
            cx, cz = x0 + (i + .5) * dx, z0 + (j + .5) * dz; a, b = dx / 2, dz / 2
            p = [(-a, -b), (-a + g * a * 1.3, -b), (0, -g * b), (a - g * a * 1.3, -b), (a, -b), (a, -b + g * b * 1.3), (g * a, 0), (a, b - g * b * 1.3),
                 (a, b), (a - g * a * 1.3, b), (0, g * b), (-a + g * a * 1.3, b), (-a, b), (-a, b - g * b * 1.3), (-g * a, 0), (-a, -b + g * b * 1.3)]
            B.prisma([(cx + .985 * u, cz + .985 * v) for u, v in p], y - sal, y + .06, M)


def piezas_greca(w=2.4, h=2.4, t=.34, derecha=True, piezas=True):
    """Greca cuadrangular en espiral. Devuelve rectángulos (x0, x1, z0, z1) de sillares tallados."""
    tr = [((0, h), (w, h)), ((w, h), (w, 0)), ((w, 0), (t * 2, 0)), ((t * 2, 0), (t * 2, h - 2 * t * 1.02)),
          ((t * 2, h - 2 * t * 1.02), (w - 2 * t, h - 2 * t * 1.02)), ((w - 2 * t, h - 2 * t * 1.02), (w - 2 * t, 2.1 * t))]
    R = []
    for k, ((xa, za), (xb, zb)) in enumerate(tr):
        if abs(za - zb) < 1e-6:
            x0, x1 = sorted((xa, xb)); z = za; z0, z1 = (z - t, z) if k in (0, 4) else (z, z + t)
            if k == 2: x1 -= t
            if k == 4: x0 += t; 
            n = max(1, round((x1 - x0) / .62)) if piezas else 1; e = np.linspace(x0, x1, n + 1)
            R += [(a, b, z0, z1) for a, b in zip(e[:-1], e[1:])]
        else:
            z0, z1 = sorted((za, zb)); x = xa; x0, x1 = (x - t, x) if k in (1, 5) else (x, x + t)
            if k == 1: z1 -= t
            if k == 3: z0 += t
            if k == 5: z1 -= t
            n = max(1, round((z1 - z0) / .62)) if piezas else 1; e = np.linspace(z0, z1, n + 1)
            R += [(x0, x1, a, b) for a, b in zip(e[:-1], e[1:])]
    if not derecha: R = [(w - b, w - a, c, d) for a, b, c, d in R]
    return [r for r in R if r[1] - r[0] > .05 and r[3] - r[2] > .05]


def greca(B, x, z, w=2.4, h=2.4, t=.34, derecha=True, M=None, sal=.30, y=0.0, piezas=True, bisel=.015):
    for a, b, c, d in piezas_greca(w, h, t, derecha, piezas):
        j = .006
        B.caja(x + a + j, x + b - j, y - sal, y + .08, z + c + j, z + d - j, bisel, M)


def nariz(B, x, z, s, M, y):
    """Nariz ganchuda: tramos que salen, bajan y se enroscan hacia arriba."""
    p = np.array([(0, .02), (-.34, .06), (-.62, -.06), (-.80, -.30), (-.78, -.54), (-.60, -.60), (-.52, -.46)]) * s
    an = np.array([.26, .25, .23, .21, .18, .15, .11]) * s
    for (a, b), (c, d), g0, g1 in zip(p[:-1], p[1:], an[:-1], an[1:]):
        u = np.array([c - a, d - b]); L = np.hypot(*u); u /= L; n = np.array([-u[1], u[0]]); w = .13 * s
        a0, c0 = np.array([a, b]) - u * .03 * s, np.array([c, d]) + u * .03 * s
        v = []
        for q, g in ((a0, g0), (c0, g1)):
            for sx, k in ((-w, -1), (w, -1), (w, 1), (-w, 1)):
                e = q + n * g * k / 1.7; v.append((x + sx, y + e[0], z + e[1]))
        v = np.array(v)
        if M is not None: v = (np.c_[v, np.ones(8)] @ np.array(M).T)[:, :3]
        B.agrega(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])


def mascaron(B, x, z, s=1.0, M=None, y=0.0, con_nariz=True):
    """Mascarón de nariz larga. Centro (x, z); mide unos 1,9·s de ancho por 1,0·s de alto."""
    c = lambda a, b, d, e, g, h, bi=.012: B.caja(x + a * s, x + b * s, y + d * s, y + e * s, z + g * s, z + h * s, bi * s, M)
    c(-.95, .95, -.10, .06, -.5, .5)                                   # fondo de sillares
    c(-.66, .66, -.30, .0, .34, .48)                                   # banda de la frente
    for i in range(6): c(-.60 + i * .205, -.60 + i * .205 + .13, -.35, -.28, .365, .455)
    for k in (-1, 1):
        lo, hi = sorted((k * .18, k * .62))
        c(lo, hi, -.34, .0, .18, .31)                                  # ceja
        c(lo, hi, -.28, .0, -.16, -.06)                                # párpado inferior
        c(*sorted((k * .18, k * .25)), -.28, .0, -.06, .18); c(*sorted((k * .55, k * .62)), -.28, .0, -.06, .18)
        R = Matrix.Translation((x + k * .40 * s, y - .10 * s, z + .05 * s))
        T = (M if M is not None else Matrix()) @ R
        B.cilindro((0, 0), .125 * s, -.09 * s, .09 * s, 12, M=T)       # globo del ojo
        o0, o1 = sorted((k * .68, k * .95))                            # orejera
        c(o0, o1, -.24, .0, -.14, .28); c(o0 + .07, o1 - .07, -.31, .0, -.02, .16)
        c(o0 + .03, o1 - .03, -.20, .0, .31, .45); c(o0 + .03, o1 - .03, -.20, .0, -.34, -.18)
    c(-.60, .60, -.26, .0, -.26, -.18)                                 # labio
    for i in range(6):                                                # dientes
        a = -.52 + i * .18
        if con_nariz and -.16 < a + .05 < .16: continue
        c(a, a + .13, -.24, .0, -.42, -.27)
    c(-.60, .60, -.20, .0, -.50, -.43)
    if con_nariz: nariz(B, x, z + .20 * s, s, M, y - .16 * s)


def columnillas(B, x0, x1, z0, z1, M=None, r=.13, atado=True, y=0.0):
    """Medias columnas adosadas con ataduras en los extremos y al centro."""
    n = max(1, int((x1 - x0) / (2.15 * r))); dx = (x1 - x0) / n
    for i in range(n):
        cx = x0 + (i + .5) * dx; B.cilindro((cx, y), r, z0, z1, 10, M=M)
        if atado:
            zm = (z0 + z1) / 2
            for a, b in ((z0, z0 + .14), (zm - .1, zm + .1), (z1 - .14, z1)): B.cilindro((cx, y), r * 1.22, a, b, 10, M=M)


def moldura(B, x0, x1, z, M=None, s=1.0, y=0.0, sal=.30):
    """Moldura media o cornisa de tres miembros: inclinado, recto e inclinado invertido."""
    a, b, c = .26 * s, .20 * s, .26 * s; o = y + .06
    perf = [(o, 0), (y - .06, 0), (y - sal, a), (y - sal, a + b), (y - .06, a + b + c), (o, a + b + c)]
    v = [(x, p, z + q) for x in (x0, x1) for p, q in perf]; k = len(perf)
    v = np.array(v)
    if M is not None: v = (np.c_[v, np.ones(len(v))] @ np.array(M).T)[:, :3]
    B.agrega(v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)])
    return a + b + c


def choza(B, x, z, s=1.0, M=None, y=0.0):
    """Casa de techo de palma (na) tallada sobre las puertas del edificio sur."""
    c = lambda a, b, d, e, g, h: B.caja(x + a * s, x + b * s, y + d * s, y + e * s, z + g * s, z + h * s, .012 * s, M)
    c(-1.0, -.42, -.22, .0, 0, 1.0); c(.42, 1.0, -.22, .0, 0, 1.0); c(-.42, .42, -.22, .0, .80, 1.0)
    for i in range(4):
        w = 1.16 - i * .09; c(-w, w, -.36 + i * .05, .0, 1.0 + i * .17, 1.0 + i * .17 + .16)
