"""Perfiles, texturas y mallas de las vasijas del reel (unidad: 1 = 10 cm).

Las formas siguen fotografías y descripciones de Documentos en barro (FCAS, 2008); ver docs/fuentes.md.
Escribe public/modelos/*.glb, public/tex/<vasija>-{color,normal,rug}.jpg y src/data/perfiles.json
Uso: python tools/vasijas.py [malla|tex] [nombre ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator

from arcilla import guarda, guarda_pbr, hexa, mezcla, normales, rasgunos, ruido, suave, superficie

RAIZ = Path(__file__).resolve().parent.parent
MOD = RAIZ / 'public/modelos'
TEX = RAIZ / 'public/tex'

# (radio, altura) del exterior, de la base al borde; g = grosor de pared; esc = piezas de la fuente
PERFILES = {
    # Urna polícroma de estilo mixteco, pieza 2: 25 cm de alto, 30,5 cm de diámetro
    'urna': dict(g=.085, p=[(0, 0), (.30, .015), (.62, .10), (.86, .30), (.985, .58), (1.02, .90), (1.03, 1.25), (1.05, 1.60), (1.09, 1.90), (1.18, 2.14), (1.33, 2.33), (1.475, 2.44), (1.525, 2.50)]),
    # Botellón café oscuro del Altiplano Central, pieza 14: 21 cm de alto
    'botellon': dict(g=.06, p=[(0, 0), (.34, .0), (.37, .03), (.52, .16), (.72, .38), (.88, .64), (.90, .74), (.82, .92), (.62, 1.09), (.40, 1.20), (.275, 1.29), (.225, 1.42), (.205, 1.60), (.212, 1.78), (.25, 1.95), (.315, 2.07), (.335, 2.10)]),
    # Jarra teotihuacana descrita en la p. 9: fondo plano, cuello alto y tan ancho como el cuerpo o más
    'teoti': dict(g=.06, p=[(0, 0), (.44, .0), (.47, .02), (.57, .16), (.64, .38), (.645, .52), (.60, .70), (.50, .86), (.435, .96), (.43, 1.06), (.47, 1.24), (.545, 1.46), (.635, 1.68), (.70, 1.83), (.725, 1.88)]),
    # Jarra con asa y vertedera, pieza 16: 22,5 cm de alto
    'jarra': dict(g=.06, p=[(0, 0), (.26, .0), (.30, .015), (.50, .13), (.69, .36), (.775, .64), (.765, .82), (.66, 1.02), (.46, 1.20), (.285, 1.34), (.215, 1.45), (.205, 1.55), (.235, 1.68), (.30, 1.84), (.375, 1.98), (.41, 2.04)]),
    # Olla sencilla, a partir de la pieza 12
    'olla': dict(g=.07, p=[(0, 0), (.38, .01), (.66, .10), (.90, .32), (1.0, .62), (.97, .86), (.84, 1.06), (.66, 1.18), (.57, 1.25), (.56, 1.34), (.62, 1.46), (.68, 1.52), (.69, 1.545)]),
    # Cajete de paredes curvas, pieza 1: 7 cm de alto, 12 cm de diámetro
    'cajete': dict(g=.04, p=[(0, 0), (.16, .005), (.34, .07), (.48, .20), (.565, .38), (.60, .56), (.60, .68), (.595, .70)]),
    # Vasija del enrollado, a partir de la pieza 28 (cuerpo de anillos): forma final alisada
    'rollo': dict(g=.10, p=[(0, 0), (.50, .0), (.56, .03), (.72, .16), (.86, .36), (.94, .60), (.94, .82), (.86, 1.02), (.72, 1.18), (.60, 1.28), (.56, 1.36), (.58, 1.42)]),
    # Sahumerio trípode calado, pieza 24: 9,8 cm de alto (cuerpo y borde divergente)
    'sahumerio': dict(g=.055, p=[(0, .0), (.30, .02), (.52, .11), (.68, .27), (.745, .46), (.725, .64), (.64, .80), (.57, .87), (.56, .95), (.62, 1.05), (.72, 1.17), (.815, 1.27), (.83, 1.29)]),
    # Vaso de fondo plano para la incisión, pieza 20: 9,2 cm de alto, 7,6 cm de diámetro
    'vaso': dict(g=.055, p=[(0, 0), (.66, .0), (.72, .03), (.745, .12), (.75, .5), (.755, .95), (.77, 1.35), (.80, 1.60), (.82, 1.70)]),
    # Cuerpo del botellón de Tláloc, pieza 25: 14,2 cm de alto
    'tlaloc': dict(g=.06, p=[(0, .02), (.22, .025), (.40, .11), (.54, .32), (.575, .54), (.52, .76), (.40, .92), (.315, 1.02), (.295, 1.14), (.295, 1.40), (.30, 1.62), (.33, 1.76), (.385, 1.87), (.40, 1.90)]),
}
TAM = {'urna': (2048, 4096)}
_ = Image


def curva(nombre, n=220):
    """Perfil exterior remuestreado por longitud de arco."""
    p = np.array(PERFILES[nombre]['p'], float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    fr, fz = PchipInterpolator(s, p[:, 0]), PchipInterpolator(s, p[:, 1])
    t = np.linspace(0, s[-1], n)
    r, z = fr(t), fz(t)
    r[0] = 0
    return r, z, t / s[-1], s[-1]


def deforma(nombre, r, z, th):
    """Irregularidad de una pieza hecha a mano (nunca de torno) y pico de la jarra."""
    sem = sum(map(ord, nombre))
    g = np.random.default_rng(sem)
    zt = PERFILES[nombre]['p'][-1][1]
    k = np.zeros_like(th)
    for m in (2, 3, 4, 5):
        a, f, q = g.uniform(.002, .0075) / (m ** .3), g.uniform(0, 6.28), g.uniform(.5, 2.2)
        k += a * np.sin(m * th + f + q * z / zt * 2)
    rr = r * (1 + k)
    zz = z + (z / zt) ** 6 * zt * .006 * np.sin(2 * th + g.uniform(0, 6)) + (z / zt) ** 6 * zt * .003 * np.sin(5 * th + 1)
    x, y = rr * np.cos(th), rr * np.sin(th)
    if nombre == 'jarra':  # la boca se alarga hacia +x y sube; hacia -x baja
        q = suave(z, 1.48, 2.04)
        c = np.cos(th)
        pico = np.clip(c, 0, 1) ** 2.2
        x = x + q * (pico * .46 + .02 - .05 * (1 - pico))
        y = y * (1 - q * pico * .42)
        zz = zz + q * (pico * .30 - .10 * np.clip(-c, 0, 1))
    return x, y, zz


def interior(nombre, r, z):
    """Desplaza el perfil hacia adentro el grosor de la pared."""
    g = PERFILES[nombre]['g']
    dr, dz = np.gradient(r), np.gradient(z)
    L = np.hypot(dr, dz) + 1e-9
    ri, zi = r - dz / L * g, z + dr / L * g
    ri[0] = 0
    return np.maximum(ri, 0), np.minimum(zi, z.max() - g * .15)


def rejilla(x, y, z, uv, voltea=False):
    """Malla de una rejilla (nv, nu) con normales suaves y costura cerrada."""
    nv, nu = x.shape
    P = np.stack([x, z, -y], -1).reshape(-1, 3)  # Y arriba
    i = np.arange((nv - 1) * nu).reshape(nv - 1, nu)[:, :-1].ravel()
    f = np.concatenate([np.stack([i, i + 1, i + nu], 1), np.stack([i + 1, i + nu + 1, i + nu], 1)])
    if voltea:
        f = f[:, ::-1]
    G = P.reshape(nv, nu, 3)
    du = np.empty_like(G)
    du[:, 1:-1] = G[:, 2:] - G[:, :-2]
    du[:, 0] = du[:, -1] = G[:, 1] - G[:, -2]
    dv = np.gradient(G, axis=0)
    N = np.cross(du, dv)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    for fila in (0, 1):
        if np.ptp(np.linalg.norm(G[fila][:, [0, 2]], axis=1)) < 1e-6 and np.linalg.norm(G[fila][:, [0, 2]], axis=1).max() < 1e-6:
            m = N[fila + 1].mean(0)
            N[fila] = m / np.linalg.norm(m)
    if voltea:
        N = -N
    return P, f, N.reshape(-1, 3), uv.reshape(-1, 2)


def malla(P, f, N, uv):
    m = trimesh.Trimesh(P, f, vertex_normals=N, process=False)
    m.visual = trimesh.visual.TextureVisuals(uv=uv)
    return m


def paredes(nombre, nu=193, nv=150):
    r, z, v, L = curva(nombre, nv)
    ri, zi = interior(nombre, r, z)
    th = np.linspace(0, 2 * np.pi, nu)
    T, R = np.meshgrid(th, r)
    Z = np.broadcast_to(z[:, None], R.shape)
    V = np.broadcast_to(v[:, None], R.shape)
    ext = deforma(nombre, R, Z, T)
    Ti, Ri = np.meshgrid(th, ri)
    Zi = np.broadcast_to(zi[:, None], Ri.shape)
    inn = deforma(nombre, Ri, Zi, T)
    return T, V, ext, inn, L


def labio(ext, inn, n=9):
    """Borde redondeado que une pared exterior e interior."""
    a = np.stack(ext, -1)[-1]
    b = np.stack(inn, -1)[-1]
    c = (a + b) / 2
    s = np.linspace(0, np.pi, n)[:, None, None]
    up = np.array([0, 0, 1.0]) * np.linalg.norm(a - b, axis=1).mean() * .55
    return tuple(np.moveaxis(c + (a - c) * np.cos(s) + up * np.sin(s), -1, 0))


def vasija(nombre):
    T, V, ext, inn, L = paredes(nombre)
    U = T / (2 * np.pi)
    esc = trimesh.Scene()
    esc.add_geometry(malla(*rejilla(*ext, np.stack([U, V], -1))), 'ext', 'ext')
    lb = labio(ext, inn)
    vb = np.broadcast_to(np.linspace(.985, 1.0, lb[0].shape[0])[:, None], lb[0].shape)
    esc.add_geometry(malla(*rejilla(*lb, np.stack([np.broadcast_to(U[0], lb[0].shape), vb], -1))), 'labio', 'labio')
    esc.add_geometry(malla(*rejilla(*inn, np.stack([U * 2, V], -1), voltea=True)), 'int', 'int')
    if nombre == 'jarra':
        esc.add_geometry(asa([(-.36, 1.86), (-.62, 1.92), (-.80, 1.72), (-.83, 1.42), (-.74, 1.12), (-.60, .98)], .085), 'asa', 'asa')
    if nombre == 'tlaloc':
        esc.add_geometry(asa([(-.30, 1.74), (-.56, 1.80), (-.72, 1.60), (-.73, 1.28), (-.62, 1.0), (-.44, .86)], .078), 'asa', 'asa')
    if nombre == 'sahumerio':
        for k in range(3):
            a = np.pi / 2 + k * 2 * np.pi / 3
            esc.add_geometry(soporte(a), f'pie{k}', f'pie{k}')
    esc.export(MOD / f'{nombre}.glb')
    print(nombre, 'malla', sum(len(g.faces) for g in esc.geometry.values()))


def tubo(pts, rad, nu=28, nv=64, plano=1.0):
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    f = PchipInterpolator(s, pts)
    t = np.linspace(0, s[-1], nv)
    C = f(t)
    D = np.gradient(C, axis=0)
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    ref = np.array([0, 1.0, 0]) if abs(D[:, 1]).mean() < .7 else np.array([0, 0, 1.0])
    A = np.cross(D, ref)
    A /= np.linalg.norm(A, axis=1, keepdims=True)
    B = np.cross(D, A)
    th = np.linspace(0, 2 * np.pi, nu)
    rd = rad(t / s[-1]) if callable(rad) else np.full(nv, rad)
    G = C[:, None] + rd[:, None, None] * (np.cos(th)[None, :, None] * A[:, None] + plano * np.sin(th)[None, :, None] * B[:, None])
    return G, th, t / s[-1]


def asa(pts, rad):
    p = [(x, 0.0, z) for x, z in pts]
    G, th, t = tubo(p, lambda q: rad * (1 + .35 * np.abs(q - .5) ** 2 * 4), plano=1.25)
    U, V = np.meshgrid(th / (2 * np.pi) * .12 + .4, t * .5 + .3)
    return malla(*rejilla(G[..., 0], G[..., 1], G[..., 2], np.stack([U, V], -1)))


def soporte(a):
    d = np.array([np.cos(a), np.sin(a), 0])
    p = [d * .46 + [0, 0, .22], d * .60 + [0, 0, .05], d * .74 + [0, 0, -.17], d * .80 + [0, 0, -.33], d * .81 + [0, 0, -.375]]
    G, th, t = tubo(p, lambda q: .20 * (1 - q) ** .8 + .075 * np.sqrt(np.clip(1 - q ** 14, 0, 1)) + .002)
    U, V = np.meshgrid(th / (2 * np.pi) * .3, t * .2 + .05)
    return malla(*rejilla(G[..., 0], G[..., 1], G[..., 2], np.stack([U, V], -1)))


# ------------------------------------------------------------------ regiones sobre la pared (tepalcates y calado)
def region(nombre, campo, nu, nv, u0=0.0, u1=1.0, v0=0.0, v1=1.0, bisel=.0):
    """Extrae {campo>0} de la pared como sólido con cara exterior, interior y cantos (marching squares)."""
    r, z, v, L = curva(nombre, 400)
    ri, zi = interior(nombre, r, z)
    us, vs = np.linspace(u0, u1, nu), np.linspace(v0, v1, nv)
    U, V = np.meshgrid(us, vs)
    F = campo(U, V)
    idx, pts, tri = {}, [], []

    def vert(i, j):
        k = ('v', i, j)
        if k not in idx:
            idx[k] = len(pts)
            pts.append((us[j], vs[i]))
        return idx[k]

    def cruce(i, j, i2, j2):
        k = ('e',) + tuple(sorted([(i, j), (i2, j2)]))
        if k not in idx:
            a, b = F[i, j], F[i2, j2]
            q = np.clip(a / (a - b), .02, .98)
            idx[k] = len(pts)
            pts.append((us[j] + (us[j2] - us[j]) * q, vs[i] + (vs[i2] - vs[i]) * q))
        return idx[k]

    canto = []
    S = F > 0
    for i in range(nv - 1):
        fila = S[i, :-1].astype(int) + S[i, 1:] + S[i + 1, :-1] + S[i + 1, 1:]
        for j in np.nonzero(fila)[0]:
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            pol = []
            for k in range(4):
                a, b = c[k], c[(k + 1) % 4]
                if S[a]:
                    pol.append(vert(*a))
                if S[a] != S[b]:
                    pol.append(cruce(*a, *b))
            n = len(pol)
            for k in range(1, n - 1):
                tri.append((pol[0], pol[k], pol[k + 1]))
            if n > 2 and fila[j] < 4:
                for k in range(n):
                    a, b = pol[k], pol[(k + 1) % n]
                    if a in cruces_set(idx) and b in cruces_set(idx):
                        canto.append((a, b))
    if not tri:
        return None
    Q = np.array(pts)
    tri = np.array(tri)

    def lado(rr, zz):
        R, Z = np.interp(Q[:, 1], v, rr), np.interp(Q[:, 1], v, zz)
        x, y, zc = deforma(nombre, R, Z, Q[:, 0] * 2 * np.pi)
        return np.stack([x, zc, -y], 1)

    A, B = lado(r, z), lado(ri, zi)
    e = 1e-3

    def norm_ext(dv, du):
        q0 = Q.copy()
        R, Z = np.interp(np.clip(q0[:, 1] + dv, 0, 1), v, r), np.interp(np.clip(q0[:, 1] + dv, 0, 1), v, z)
        x, y, zc = deforma(nombre, R, Z, (q0[:, 0] + du) * 2 * np.pi)
        return np.stack([x, zc, -y], 1)
    N = np.cross(norm_ext(0, e) - norm_ext(0, -e), norm_ext(e, 0) - norm_ext(-e, 0))
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    # contorno: aristas usadas una sola vez
    ar = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1)
    dirig = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    _, inv, cta = np.unique(ar, axis=0, return_inverse=True, return_counts=True)
    bor = dirig[cta[inv.ravel()] == 1]
    return Q, tri, A, B, N, bor


def cruces_set(idx, _c={}):
    k = id(idx)
    if _c.get('k') != k or _c.get('n') != len(idx):
        _c.update(k=k, n=len(idx), s={v for q, v in idx.items() if q[0] == 'e'})
    return _c['s']


def solido(reg, origen=None, tramos=4, rugoso=.012, sem=0):
    """Escena con 'ext', 'int' y 'canto' de una región; devuelve mallas y centro."""
    Q, tri, A, B, N, bor = reg
    c = (A.mean(0) + B.mean(0)) / 2 if origen is None else np.asarray(origen)
    uvA = np.stack([Q[:, 0], Q[:, 1]], 1)
    ext = malla(A - c, tri, N, uvA)
    inn = malla(B - c, tri[:, ::-1], -N, uvA * [2, 1])
    g = np.random.default_rng(sem)
    P, f, uv = [], [], []
    for a, b in bor:  # franja de rotura con relieve irregular
        base = len(P)
        for k in range(tramos + 1):
            q = k / tramos
            for w in (a, b):
                h = np.sin(w * 12.9898 + k * 78.233 + sem) * 43758.5453
                j = (h - np.floor(h) - .5) * 2 * rugoso * np.sin(np.pi * q)
                P.append(A[w] * (1 - q) + B[w] * q + N[w] * 0 + j * np.cross(N[w], [0, 1, 0.3]) - c)
                uv.append((w * .013 % 1, q))
        for k in range(tramos):
            i = base + 2 * k
            f += [(i, i + 2, i + 1), (i + 1, i + 2, i + 3)]
    P = np.array(P)
    m = trimesh.Trimesh(P, np.array(f), process=False)
    m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=5)
    canto = trimesh.Trimesh(m.vertices, m.faces, process=False)
    vn = canto.vertex_normals.copy()
    uvc = np.stack([canto.vertices[:, 0] + canto.vertices[:, 2], canto.vertices[:, 1]], 1)
    canto = malla(canto.vertices, canto.faces, vn, uvc)
    del g
    return ext, inn, canto, c


def tepalcates(nombre, n, sem, salida, nu=300, nv=190):
    """Rompe la vasija en n fragmentos (Voronoi con bordes irregulares sobre la superficie desplegada)."""
    r, z, v, L = curva(nombre, 400)
    g = np.random.default_rng(sem)
    # semillas con densidad proporcional al área
    acu = np.cumsum(r)
    vs = np.interp((np.arange(n) + .5) / n * acu[-1], acu, v)
    us = (np.arange(n) * .61803398875 + g.uniform(-.05, .05, n)) % 1
    vs = np.clip(vs + g.uniform(-.03, .03, n), .06, .97)
    hum = [ruido(256, 256, e, sem + k, 2.4) for k, e in enumerate((90, 90, 22, 22))]

    def dist(U, V):
        i = (np.clip(V, 0, 1) * 255).astype(int)
        j = ((U % 1) * 255).astype(int)
        U2 = U + .013 * hum[0][i, j] + .0035 * hum[2][i, j]
        V2 = V + .020 * hum[1][i, j] + .0045 * hum[3][i, j]
        rr = np.interp(V2, v, r)
        D = []
        for a, b in zip(us, vs):
            du = (U2 - a + .5) % 1 - .5
            rm = (rr + np.interp(b, v, r)) / 2
            D.append(np.sqrt((du * 2 * np.pi * rm) ** 2 + ((V2 - b) * L) ** 2 + 1e-9))
        return np.array(D)
    esc = trimesh.Scene()
    info = []
    for k in range(n):
        def campo(U, V, k=k):
            D = dist(U, V)
            otro = np.min(np.delete(D, k, 0), 0)
            c = otro - D[k] - .004
            c[0] = np.minimum(c[0], -1e-3) if V[0, 0] <= 0 else c[0]
            c[-1] = np.minimum(c[-1], -1e-3) if V[-1, 0] >= 1 else c[-1]
            return c
        reg = region(nombre, campo, nu, nv, us[k] - .5, us[k] + .5, 0.004, .999)
        if reg is None:
            continue
        ext, inn, canto, c = solido(reg, sem=k, rugoso=.014)
        for t, m in (('ext', ext), ('int', inn), ('canto', canto)):
            esc.add_geometry(m, f't{k:02d}_{t}', f't{k:02d}_{t}')
        info.append(dict(id=k, c=[round(float(q), 4) for q in c], u=round(float(us[k]), 4), v=round(float(vs[k]), 4), area=round(float(ext.area), 3)))
    esc.export(MOD / f'{salida}.glb')
    (RAIZ / 'src/data' / f'{salida}.json').write_text(json.dumps(info))
    print(salida, len(info), 'fragmentos', sum(len(q.faces) for q in esc.geometry.values()))


def calado():
    """Pared del sahumerio con ventanas atravesadas y los tacos recortados por separado (pieza 24)."""
    nombre = 'sahumerio'
    N = 12

    def hueco(U, V):
        a = (U * N) % 1 - .5
        # ventana rectangular de esquinas redondeadas y triángulo entre módulos
        rect = .055 - np.maximum(np.abs(a) * .62 - .055, np.abs(V - .575) - .040)
        x = np.abs((U * N + .5) % 1 - .5)
        tri = np.minimum(.030 - (V - .478), (V - .446)) * 1.0
        tri = np.minimum(tri, .15 - x - (V - .446) * 3.2)
        return np.maximum(np.minimum(.055 - np.abs(a) * .62, .055 - np.abs(V - .575)), tri * .8) * 1.0 + 0 * rect

    def pared(U, V):
        return np.minimum(-hueco(U, V), 1.0)
    esc = trimesh.Scene()
    reg = region(nombre, pared, 420, 170, 0, 1, .002, .999)
    ext, inn, canto, _ = solido(reg, origen=(0, 0, 0), rugoso=.004)
    for t, m in (('ext', ext), ('int', inn), ('canto', canto)):
        esc.add_geometry(m, t, t)
    for k in range(3):
        esc.add_geometry(soporte(np.pi / 2 + k * 2 * np.pi / 3), f'pie{k}', f'pie{k}')
    cen = []
    for k in range(N):
        def taco(U, V, k=k):
            return np.minimum(hueco(U, V), .0 + np.where((np.abs((U - (k + .5) / N + .5) % 1 - .5) < .35 / N) & (V > .5), 1, -1))
        reg = region(nombre, taco, 36, 36, k / N, (k + 1) / N, .49, .66)
        e, i, c, o = solido(reg, rugoso=.004, sem=k)
        for t, m in (('ext', e), ('int', i), ('canto', c)):
            esc.add_geometry(m, f'taco{k:02d}_{t}', f'taco{k:02d}_{t}')
        cen.append([round(float(q), 4) for q in o])
    esc.export(MOD / 'calado.glb')
    (RAIZ / 'src/data/calado.json').write_text(json.dumps(cen))
    print('calado', sum(len(q.faces) for q in esc.geometry.values()))


# ------------------------------------------------------------------ pintura
class Lienzo:
    """Pigmentos dibujados sobre la superficie desplegada (u, v) con supermuestreo 2x."""

    def __init__(self, h, w):
        self.h, self.w = h, w
        self.rgb = Image.new('RGB', (w * 2, h * 2), (0, 0, 0))
        self.a = Image.new('L', (w * 2, h * 2), 0)
        self.d, self.m = ImageDraw.Draw(self.rgb), ImageDraw.Draw(self.a)

    def px(self, pts):
        return [(u * self.w * 2, (1 - v) * self.h * 2) for u, v in pts]

    def pol(self, pts, c):
        q = self.px(pts)
        self.d.polygon(q, fill=c)
        self.m.polygon(q, fill=255)

    def lin(self, pts, c, g):
        q = self.px(pts)
        for d, col in ((self.d, c), (self.m, 255)):
            d.line(q, fill=col, width=int(g * 2), joint='curve')
            for x, y in (q[0], q[-1]):
                d.ellipse([x - g, y - g, x + g, y + g], fill=col)

    def banda(self, v0, v1, c):
        self.pol([(0, v0), (1, v0), (1, v1), (0, v1)], c)

    def ovalo(self, u, v, ru, rv, c, giro=0.0):
        t = np.linspace(0, 2 * np.pi, 40)
        x, y = ru * np.cos(t), rv * np.sin(t)
        k = self.w / self.h
        X, Y = x * np.cos(giro) - y / k * np.sin(giro), x * k * np.sin(giro) + y * np.cos(giro)
        self.pol(list(zip(u + X, v + Y)), c)

    def fin(self):
        rgb = np.asarray(self.rgb.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255
        a = np.asarray(self.a.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255
        # evita halos negros en los bordes del pigmento
        return np.where(a[..., None] > .02, np.clip(rgb / np.maximum(a[..., None], .02), 0, 1), rgb), a


OCRE, NEGRO, GUINDA, CREMA, NARANJA = '#C9772F', '#2B1C19', '#6F2A22', '#E4D3B6', '#C65F2A'


def pinta(L, h, w, seed, desgaste=.5):
    """Aplica pigmento con pérdidas, craquelado y pulimento sobre la pasta."""
    base = superficie(h, w, '#B4673F', seed, pulido=.42, manchas=.35, desgaste=.4)
    col, alt, rug = base
    rgb, a = L.fin()
    e = w / 4096
    n1, n2, n3 = ruido(h, w, 420 * e, seed + 20), ruido(h, w, 60 * e, seed + 21, 1.7), ruido(h, w, 10 * e, seed + 22, 1.3)
    perd = suave(n1 * .55 + n2 * .75 + n3 * .55, 1.9 - 1.1 * desgaste, 2.5 - 1.1 * desgaste)
    ray = rasgunos(h, w, int(420 * desgaste), seed + 23, (40 * e, 420 * e), max(1, int(2 * e)), .5)
    vid = a * (1 - perd) * (1 - .75 * ray)
    tono = (1 + .07 * n2 + .05 * n3 + .05 * ruido(h, w, 9 * e, seed + 24, 1.4, aniso=(1, 9)))[..., None]
    col = mezcla(col, np.clip(rgb * tono, 0, 1), vid * .96)
    alt = alt + vid * 1.6 * e + .3 * n3 * vid * e
    rug = rug * (1 - vid) + vid * (.40 + .05 * n2 + .04 * n3)
    return np.clip(col, 0, 1), alt, np.clip(rug, .2, 1)


def greca(L, u0, u1, v0, v1, c, inv=False, borde=None):
    """Xicalcoliuhqui: pirámide escalonada rematada en voluta. Ocupa [u0,u1]×[v0,v1]."""
    f = (lambda x, y: (u1 - x * (u1 - u0), v1 - y * (v1 - v0))) if inv else (lambda x, y: (u0 + x * (u1 - u0), v0 + y * (v1 - v0)))
    esc = [(0, 0)]
    n = 5
    for k in range(n):  # escalones ascendentes
        esc += [(k * .095, (k + 1) * .155), ((k + 1) * .095, (k + 1) * .155)]
    esc += [(.50, .775), (.62, .775), (.62, 0)]
    t = np.linspace(0, 1, 60)
    asp = (u1 - u0) * L.w / ((v1 - v0) * L.h)
    cx, cy = .755, .50
    ang = np.pi * .75 - t * np.pi * 2.9
    rad = .36 * (1 - t) ** .8 + .05
    vol = [(cx + rad_ * np.cos(a_) / asp, cy + rad_ * np.sin(a_)) for rad_, a_ in zip(rad, ang)]
    g = .15 * (v1 - v0) * L.h
    if borde:
        L.pol([f(x, y) for x, y in esc], borde)
        L.lin([f(x, y) for x, y in esc] + [f(0, 0)], borde, g * .28)
        L.lin([f(x, y) for x, y in vol], borde, g * 1.32)
    L.pol([f(x, y) for x, y in esc], c)
    L.lin([f(.50, .70)] + [f(x, y) for x, y in vol], c, g * .92)


def tex_urna():
    h, w = TAM['urna']
    L = Lienzo(h, w)
    g = np.random.default_rng(5)
    r, z, v, _ = curva('urna', 400)
    V = lambda alt: float(np.interp(alt, z, v))  # noqa: E731
    b0, b1, b2, b3, b4 = V(1.02), V(1.10), V(1.50), V(1.57), V(1.90)
    L.banda(V(.70), b0, GUINDA)
    L.banda(b0, b1, CREMA)
    # banda de recuadros: rosetón con cuatro numerales y pedernal, alternados
    L.banda(b1, b2, NARANJA)
    n = 12
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        c = (b1 + b2) / 2
        hb = b2 - b1
        L.pol([(u0 - .0065, b1), (u0 + .0065, b1), (u0 + .0065, b2), (u0 - .0065, b2)], NEGRO)
        L.pol([(u0 - .0035, b1), (u0 + .0035, b1), (u0 + .0035, b2), (u0 - .0035, b2)], CREMA)
        um = (u0 + u1) / 2
        kx = h / w
        for _q in range(46):
            uu, vv = g.uniform(u0 + .012, u1 - .012), g.uniform(b1 + .008, b2 - .008)
            L.ovalo(uu, vv, .0016, .0034, NEGRO)
        if k % 2:
            R = hb * .30
            L.ovalo(um, c, R * kx * 1.12, R * 1.12, NEGRO)
            for q in range(10):
                a = q / 10 * 2 * np.pi
                L.ovalo(um + np.cos(a) * R * .74 * kx, c + np.sin(a) * R * .74, R * .19 * kx, R * .19, CREMA)
            L.ovalo(um, c, R * .42 * kx, R * .42, GUINDA)
            L.ovalo(um, c, R * .16 * kx, R * .16, CREMA)
            for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
                p = (um + sx * hb * .36 * kx, c + sy * hb * .35)
                for rr, cc in ((.105, NEGRO), (.085, CREMA), (.035, NEGRO)):
                    L.ovalo(*p, hb * rr * kx, hb * rr, cc)
        else:
            t = np.linspace(0, np.pi, 24)
            pd = lambda s: [(um + (np.cos(a) * hb * .40 * s) * kx, c - hb * .06 + (np.sin(a) * .62 - .10) * hb * .55 * s) for a in t]  # noqa: E731
            L.pol(pd(1.12), NEGRO)
            L.pol(pd(1.0), CREMA)
            L.pol(pd(.66), GUINDA)
            L.pol(pd(.44), CREMA)
            for q in range(7):
                a = np.pi * (q + .5) / 7
                L.ovalo(um + np.cos(a) * hb * .335 * kx, c - hb * .06 + (np.sin(a) * .62 - .10) * hb * .46, hb * .032 * kx, hb * .032, NEGRO)
            for sx, sy in ((-1, 1), (1, -1)):
                p = (um + sx * hb * .37 * kx, c + sy * hb * .37)
                for rr, cc in ((.10, NEGRO), (.08, CREMA), (.033, NEGRO)):
                    L.ovalo(*p, hb * rr * kx, hb * rr, cc)
    L.banda(b2, b3, CREMA)
    # banda de grecas escalonadas, alternadas e invertidas
    L.banda(b3, b4, GUINDA)
    m = 14
    for k in range(m):
        u0, u1 = k / m, (k + 1) / m
        d = .012
        greca(L, u0 + .002, u1 - .002, b3 + d * .4, b4 - d, OCRE if k % 2 else NEGRO, borde=CREMA)
    for q, cc, gg in ((b0, NEGRO, 9), (b1, NEGRO, 11), (b2, NEGRO, 11), (b3, NEGRO, 11), (b4, NEGRO, 11)):
        L.lin([(-.01, q), (1.01, q)], cc, gg)
    b5 = V(1.99)
    L.banda(b4, b5, CREMA)
    L.lin([(-.01, b5), (1.01, b5)], NEGRO, 10)
    b6 = v[np.searchsorted(z, 2.42)]
    L.banda(b5, float(b6), OCRE)
    for k in range(18):  # motivos alargados verticales de la banda superior
        u = (k + .5) / 18
        if k % 2:
            L.pol([(u - .010, b5), (u + .010, b5), (u + .004, float(b6)), (u - .004, float(b6))], NEGRO)
            for q in range(4):
                vv = b5 + (float(b6) - b5) * (q + .5) / 4
                L.lin([(u - .010, vv), (u + .010, vv + .004)], GUINDA, 5)
        else:
            L.pol([(u - .012, b5), (u + .012, b5), (u + .012, float(b6)), (u - .012, float(b6))], NEGRO)
            L.pol([(u - .0085, b5), (u + .0085, b5), (u + .0085, float(b6)), (u - .0085, float(b6))], CREMA)
            L.pol([(u - .004, b5), (u + .004, b5), (u + .004, float(b6)), (u - .004, float(b6))], NEGRO)
            for s in (-1, 1):
                tt = np.linspace(0, 1, 24)
                aa = np.pi * (1.5 if s > 0 else -.5) + s * tt * np.pi * 1.7
                L.lin([(u + s * .017 + .008 * (1 - .6 * q) * np.cos(a), b5 + (float(b6) - b5) * .55 + .016 * (1 - .6 * q) * np.sin(a)) for q, a in zip(tt, aa)], CREMA, 7)
        for q in range(5):
            L.ovalo(u + .0277 + g.uniform(-.006, .006), b5 + .012 + q * .003 + g.uniform(0, .03), .0014, .005, GUINDA)
    L.banda(float(b6), 1, NEGRO)
    guarda_pbr(TEX, 'urna', *pinta(L, h, w, 11, .42), fuerza=1.3)


def tex_jarra():
    h, w = 1024, 2048
    col, alt, rug = superficie(h, w, '#7E2E26', 41, pulido=.30, manchas=.35, desgaste=.75, claro='#B8644E', oscuro='#33130F')
    L = Lienzo(h, w)
    r, z, v, _ = curva('jarra', 400)
    V = lambda a: float(np.interp(a, z, v))  # noqa: E731
    K = '#1C1413'
    for a in (.86, .905, 1.20, 1.245):
        L.lin([(-.01, V(a)), (1.01, V(a))], K, 9)
    L.banda(V(1.38), V(1.47), K)
    for k in range(8):  # espirales en el hombro
        u = (k + .5) / 8
        t = np.linspace(0, 1, 60)
        a = t * np.pi * 4.2 * (1 if k % 2 else -1)
        R = .006 + t * .034
        L.lin([(u + R_ * .60 * np.cos(q), V(1.05) + R_ * 1.15 * np.sin(q)) for R_, q in zip(R, a)], K, 7)
    for k in range(8):  # bandas verticales en el cuerpo
        u = k / 8 + .02
        L.pol([(u - .012, V(.10)), (u + .012, V(.10)), (u + .014, V(.80)), (u - .014, V(.80))], K)
    rgb, a = L.fin()
    n2, n3 = ruido(h, w, 46, 60, 1.6), ruido(h, w, 7, 61, 1.2)
    vid = a * (1 - suave(n2 * .8 + n3 * .6, .4, 1.5)) * .9
    col = mezcla(col, rgb, vid)
    guarda_pbr(TEX, 'jarra', col, alt, rug, 1.2)


def tex_simple(nombre, color, seed, **k):
    h, w = 1024, 2048
    guarda_pbr(TEX, nombre, *superficie(h, w, color, seed, **k), fuerza=1.3)


def tex_sahumerio():
    h, w = 1024, 2048
    col, alt, rug = superficie(h, w, '#4A352C', 81, pulido=.62, manchas=.4, desgaste=.3, claro='#7B5847', oscuro='#1B1412')
    r, z, v, _ = curva('sahumerio', 400)
    vv = np.linspace(1, 0, h)[:, None] + .004 * ruido(h, w, 90, 82)
    nb = .1 * ruido(h, w, 14, 83)
    rojo = suave(vv + nb * .02, .452, .462) * (1 - suave(vv + nb * .02, .652, .662))
    negro = suave(vv, .655, .668)
    t = (1 + .06 * ruido(h, w, 20, 84))[..., None]
    col = mezcla(col, np.clip(hexa('#7C2F25') * t, 0, 1), rojo * .92)
    col = mezcla(col, np.clip(hexa('#241E1D') * t, 0, 1), negro * .95)
    rug = rug * (1 - negro) + negro * (.27 + .04 * ruido(h, w, 30, 85))
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    g = np.random.default_rng(8)
    for fila in np.linspace(.18, .43, 6):  # punzonado
        for k in range(70):
            if g.random() < .8:
                x, y = (k + g.uniform(-.2, .2)) / 70 * w, (1 - fila + g.uniform(-.006, .006)) * h
                d.ellipse([x - 4, y - 7, x + 4, y + 7], fill=255)
    p = np.asarray(im, np.float32) / 255
    col = mezcla(col, np.broadcast_to(hexa('#130D0B'), col.shape), p * .8)
    guarda_pbr(TEX, 'sahumerio', col, alt - p * 4, rug, 1.3)


def tex_canto():
    """Fractura: núcleo oscuro de cocción y bordes oxidados, con desgrasante a la vista."""
    h, w = 512, 1024
    col, alt, rug = superficie(h, w, '#A9623F', 91, pulido=.9, manchas=0, grano=1, desgaste=.2)
    q = np.linspace(0, 1, h)[:, None] + .05 * ruido(h, w, 80, 92) + .02 * ruido(h, w, 10, 93)
    nucleo = suave(q, .22, .40) * (1 - suave(q, .62, .80))
    col = mezcla(col, np.broadcast_to(hexa('#3B302B'), col.shape), nucleo * .8)
    guarda_pbr(TEX, 'canto', col, alt * 2.2 + 1.5 * ruido(h, w, 9, 94, 1.2), np.clip(rug + .1, 0, 1), 1.5)


def tex_varias():
    """Texturas repetibles para objetos sin despliegue propio (proyección triplanar)."""
    h = w = 1024
    guarda_pbr(TEX, 'barro', *superficie(h, w, '#A65D3A', 101, pulido=.78, manchas=.25, desgaste=.3), fuerza=1.5)
    col, alt, rug = superficie(h, w, '#6B4A3A', 111, pulido=.42, manchas=.25, grano=.25, desgaste=.0, estrias=.8, claro='#8A6552', oscuro='#4A3126')
    guarda_pbr(TEX, 'humedo', col, alt * 1.4, np.clip(rug - .02 + .08 * ruido(h, w, 120, 112), .25, .8), 1.4)
    # tierra
    a, b, c, d = ruido(h, w, 300, 121), ruido(h, w, 60, 122, 1.6), ruido(h, w, 12, 123, 1.3), ruido(h, w, 3.2, 124, 1.0)
    col = mezcla(np.broadcast_to(hexa('#6E4A32'), (h, w, 3)).copy(), np.broadcast_to(hexa('#9A7250'), (h, w, 3)), np.clip(.4 + .2 * b + .15 * c, 0, 1))
    col = mezcla(col, np.broadcast_to(hexa('#2E1D14'), (h, w, 3)), suave(-c - .5 * d, .9, 2.2) * .7)
    col *= (1 + .08 * a + .09 * d)[..., None]
    guarda_pbr(TEX, 'tierra', np.clip(col, 0, 1), 2.0 * b + 2.6 * c + 1.6 * d, np.clip(.94 + .03 * c, 0, 1), 1.0)
    # madera
    g = ruido(h, w, 120, 131, 1.7, aniso=(1, 14))
    f = ruido(h, w, 10, 132, 1.2, aniso=(1, 26))
    col = mezcla(np.broadcast_to(hexa('#6A4830'), (h, w, 3)).copy(), np.broadcast_to(hexa('#2F1E14'), (h, w, 3)), np.clip(.35 + .25 * np.sin(g * 5) + .2 * f, 0, 1))
    guarda_pbr(TEX, 'madera', np.clip(col, 0, 1), 1.2 * f + np.sin(g * 5), np.clip(.8 + .05 * f, 0, 1), 1.0)
    # piel
    p1, p2, p3 = ruido(h, w, 200, 141), ruido(h, w, 16, 142, 1.2), ruido(h, w, 5, 143, 1.0)
    col = np.broadcast_to(hexa('#9A6246'), (h, w, 3)).copy() * (1 + .05 * p1 + .03 * p2 + .02 * p3)[..., None]
    barro = suave(p1 * .8 + p2 * .5, .3, 1.3)
    col = mezcla(col, np.broadcast_to(hexa('#7D5B4A'), (h, w, 3)), barro * .75)
    guarda_pbr(TEX, 'piel', np.clip(col, 0, 1), .8 * p2 + .7 * p3 + barro * 1.6, np.clip(.56 + .2 * barro + .04 * p2, 0, 1), 1.0)
    # estuco / adobe
    q1, q2, q3 = ruido(h, w, 240, 151), ruido(h, w, 30, 152, 1.4), ruido(h, w, 6, 153, 1.1)
    col = np.broadcast_to(hexa('#A98462'), (h, w, 3)).copy() * (1 + .08 * q1 + .06 * q2 + .04 * q3)[..., None]
    guarda_pbr(TEX, 'adobe', np.clip(col, 0, 1), 2 * q2 + 1.2 * q3, np.full((h, w), .95, np.float32), 1.1)


def tex_masa():
    """Desgaste del borde de la olla de cocina: hollín en la base."""
    h, w = 1024, 2048
    col, alt, rug = superficie(h, w, '#A7603C', 71, pulido=.62, manchas=.4, desgaste=.45)
    vv = np.linspace(1, 0, h)[:, None] + .05 * ruido(h, w, 160, 72) + .02 * ruido(h, w, 20, 73)
    hol = 1 - suave(vv, .18, .56)
    col = mezcla(col, np.broadcast_to(hexa('#17110F'), col.shape), hol * .9)
    guarda_pbr(TEX, 'olla', col, alt, np.clip(rug + hol * .2, 0, 1), 1.3)


TEXTURAS = {
    'urna': tex_urna, 'jarra': tex_jarra, 'sahumerio': tex_sahumerio, 'canto': tex_canto, 'varias': tex_varias, 'olla': tex_masa,
    'botellon': lambda: tex_simple('botellon', '#49332A', 31, pulido=.32, manchas=.55, desgaste=.55, claro='#8A5A41', oscuro='#1D1513'),
    'teoti': lambda: tex_simple('teoti', '#B36F3E', 51, pulido=.40, manchas=.4, desgaste=.4, claro='#D29A63'),
    'cajete': lambda: tex_simple('cajete', '#B4522A', 61, pulido=.36, manchas=.8, desgaste=.5, oscuro='#2A1A14'),
    'tlaloc': lambda: tex_simple('tlaloc', '#8A6B55', 77, pulido=.80, manchas=.45, desgaste=.5, claro='#B08E74', oscuro='#4A352A'),
    'interior': lambda: tex_simple('interior', '#8F5A40', 88, pulido=.72, manchas=.55, desgaste=.3, oscuro='#33231C'),
}
MALLAS = {n: (lambda n=n: vasija(n)) for n in PERFILES}
MALLAS['tep-urna'] = lambda: tepalcates('urna', 26, 7, 'tep-urna')
MALLAS['tep-olla'] = lambda: tepalcates('olla', 20, 13, 'tep-olla')
MALLAS['calado'] = calado

if __name__ == '__main__':
    que = sys.argv[1] if len(sys.argv) > 1 else 'todo'
    sel = sys.argv[2:]
    MOD.mkdir(parents=True, exist_ok=True)
    TEX.mkdir(parents=True, exist_ok=True)
    if que in ('malla', 'todo'):
        for n, f in MALLAS.items():
            if not sel or n in sel:
                f()
        d = {}
        for n in PERFILES:
            r, z, v, L = curva(n, 90)
            ri, zi = interior(n, r, z)
            d[n] = dict(ext=[[round(float(a), 4), round(float(b), 4)] for a, b in zip(r, z)], int=[[round(float(a), 4), round(float(b), 4)] for a, b in zip(ri, zi)])
        (RAIZ / 'src/data/perfiles.json').write_text(json.dumps(d))
    if que in ('tex', 'todo'):
        for n, f in TEXTURAS.items():
            if not sel or n in sel:
                f()
                print('tex', n)
_ = (guarda, normales)
