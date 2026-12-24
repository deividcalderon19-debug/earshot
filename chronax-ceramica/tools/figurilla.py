"""Figurilla hueca de molde y su molde de dos valvas, por funciones de distancia y marching cubes.

La figura parte de la pieza 27 de Documentos en barro (figura antropomorfa elaborada en molde, Centro de Veracruz); es ilustrativa.
Salida: public/modelos/{figurilla,molde-a,molde-b}.glb
"""
from pathlib import Path

import numpy as np
import trimesh
from skimage import measure

R = Path(__file__).resolve().parent.parent
q = 0.0125
xs, ys, zs = np.arange(-1.12, 1.12, q), np.arange(-0.14, 2.52, q), np.arange(-0.62, 0.66, q)
X, Y, Z = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32), zs.astype(np.float32), indexing='ij')
rng = np.random.default_rng(4)


def elip(c, r):
    a, b, d = (X - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]
    k0 = np.sqrt(a * a + b * b + d * d)
    k1 = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2 + (d / r[2]) ** 2) + 1e-6
    return k0 * (k0 - 1) / k1


def caps(a, b, r0, r1=None, ez=1.0):
    r1 = r0 if r1 is None else r1
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    px, py, pz = X - a[0], Y - a[1], (Z - a[2]) / ez
    d2 = np.array([d[0], d[1], d[2] / ez])
    t = np.clip((px * d2[0] + py * d2[1] + pz * d2[2]) / (d2 @ d2 + 1e-9), 0, 1)
    return np.sqrt((px - t * d2[0]) ** 2 + (py - t * d2[1]) ** 2 + (pz - t * d2[2]) ** 2) - (r0 + (r1 - r0) * t)


def disco(c, r, e, eje=2):
    p = [X - c[0], Y - c[1], Z - c[2]]
    ax = p.pop(eje)
    d = np.sqrt(p[0] ** 2 + p[1] ** 2) - r
    w = np.abs(ax) - e
    return np.minimum(np.maximum(d, w), 0) + np.hypot(np.maximum(d, 0), np.maximum(w, 0)) - 0.02


def su(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def sr(a, b, k):
    return -su(-a, b, k)


# cuerpo de brazos y piernas cortos
f = elip((0, 0.82, 0), (0.43, 0.52, 0.27))
f = su(f, caps((-0.21, 0.55, 0.0), (-0.27, 0.13, 0.02), 0.21, 0.185, .85), .10)
f = su(f, caps((0.21, 0.55, 0.0), (0.27, 0.13, 0.02), 0.21, 0.185, .85), .10)
f = su(f, caps((-0.36, 1.10, 0.0), (-0.72, 0.90, 0.05), 0.15, 0.125, .85), .10)
f = su(f, caps((0.36, 1.10, 0.0), (0.72, 0.90, 0.05), 0.15, 0.125, .85), .10)
f = np.maximum(f, -(Y - 0.0))
f = su(f, caps((0, 1.2, 0), (0, 1.42, 0), 0.20), .08)  # cuello
# cabeza
c = elip((0, 1.68, 0.02), (0.44, 0.38, 0.27))
f = su(f, c, .06)
for s in (-1, 1):
    f = su(f, disco((s * 0.47, 1.58, 0.05), 0.125, 0.045), .03)  # orejeras
    f = sr(f, disco((s * 0.47, 1.58, 0.15), 0.045, 0.05), .02)
    f = su(f, elip((s * 0.165, 1.70, 0.255), (0.105, 0.07, 0.05)), .02)
    f = sr(f, elip((s * 0.165, 1.70, 0.315), (0.045, 0.036, 0.05)), .012)
    f = su(f, caps((s * 0.07, 1.80, 0.265), (s * 0.27, 1.80, 0.22), 0.026, 0.02), .03)
f = su(f, caps((0, 1.76, 0.27), (0, 1.60, 0.33), 0.036, 0.062), .035)
f = su(f, caps((-0.10, 1.475, 0.235), (0.10, 1.475, 0.235), 0.038), .02)
f = sr(f, caps((-0.075, 1.478, 0.283), (0.075, 1.478, 0.283), 0.014), .01)
# tocado de banda torcida
for i in range(9):
    a = (i - 4) / 4
    x0 = a * 0.62
    y0 = 2.03 - 0.10 * a * a
    f = su(f, caps((x0 - .075, y0 - .075, 0.10 - .10 * a * a), (x0 + .075, y0 + .085, 0.14 - .10 * a * a), 0.095, .085, 1.35), .018)
f = su(f, elip((0, 2.02, -0.02), (0.70, 0.14, 0.19)), .05)
# collar
for i in range(11):
    a = (i / 10 - .5) * 2.1
    f = su(f, elip((0.30 * np.sin(a), 1.30 - 0.17 * np.cos(a), 0.21 + 0.055 * np.cos(a)), (.042, .042, .035)), .012)


def guarda(sdf, nombre):
    v, t, n, _ = measure.marching_cubes(sdf, 0, spacing=(q, q, q), gradient_direction='ascent')
    v = v + [xs[0], ys[0], zs[0]]
    m = trimesh.Trimesh(v, t, process=False)
    m = max(m.split(only_watertight=False), key=lambda k: len(k.faces)) if nombre == 'figurilla' else m
    m.fix_normals()
    trimesh.smoothing.filter_taubin(m, iterations=6)
    e = trimesh.Scene()
    m = trimesh.Trimesh(m.vertices, m.faces, vertex_normals=m.vertex_normals, process=False)
    e.add_geometry(m, node_name=nombre, geom_name=nombre)
    (R / f'public/modelos/{nombre}.glb').write_bytes(e.export(file_type='glb'))
    print(nombre, len(m.faces), m.bounds.round(2).tolist())


guarda(f, 'figurilla')
# valvas: bloque ovalado menos la figura, partido en z = 0
r0 = 0.24
d = [np.abs(X) - (1.03 - r0), np.abs(Y - 1.17) - (1.27 - r0), np.abs(Z) - (0.56 - r0)]
b = np.sqrt(sum(np.maximum(a, 0) ** 2 for a in d)) + np.minimum(np.maximum(np.maximum(d[0], d[1]), d[2]), 0) - r0
k = 0.05 * np.sin(X * 7 + 1) * np.sin(Y * 5) * np.sin(Z * 6 + 2)
b = b + k * .35
hueco = f - 0.012
guarda(np.maximum(np.maximum(b, -hueco), -(Z - 0.004)), 'molde-a')
guarda(np.maximum(np.maximum(b, -hueco), (Z + 0.004)), 'molde-b')
