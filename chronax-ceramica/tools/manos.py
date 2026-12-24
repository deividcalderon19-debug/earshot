"""Manos y antebrazos a partir de la malla base de MakeHuman (recursos CC0).

Recorta el antebrazo derecho, aplica las poses por esqueleto, subdivide y guarda las posiciones de cada pose:
  public/modelos/mano.bin (float32: poses × vértices × 3), public/modelos/mano.json (índices y nombres de pose)
Uso: python tools/manos.py DIR   (DIR con base.obj, default.mhskel y default_weights.mhw)
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

RAIZ = Path(__file__).resolve().parent.parent
D = Path(sys.argv[1])
V, UV, F, g = [], [], [], None
for l in open(D / 'base.obj'):
    if l.startswith('v '):
        V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '):
        g = l.split()[1]
    elif l.startswith('f ') and g == 'body':
        F.append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
V = np.array(V)
esq = json.loads((D / 'default.mhskel').read_text())
pes = json.loads((D / 'default_weights.mhw').read_text())['weights']
HUESOS = ['lowerarm01.R', 'lowerarm02.R', 'wrist.R', 'metacarpal1.R', 'metacarpal2.R', 'metacarpal3.R', 'metacarpal4.R'] + [f'finger{a}-{b}.R' for a in range(1, 6) for b in (1, 2, 3)]
W = np.zeros((len(V), len(HUESOS)))
for k, h in enumerate(HUESOS):
    for i, w in pes[h]:
        W[i, k] = w
sel = W.sum(1) > .5
caras = [f for f in F if all(sel[i] for i in f)]
usados = np.unique(np.concatenate(caras))
mapa = -np.ones(len(V), int)
mapa[usados] = np.arange(len(usados))
tri = []
for f in caras:
    f = [mapa[i] for i in f]
    tri += [(f[0], f[1], f[2])] + ([(f[0], f[2], f[3])] if len(f) == 4 else [])
tri = np.array(tri)
P0, W0 = V[usados], W[usados]
W0 /= W0.sum(1, keepdims=True)


def junta(n):
    return V[esq['joints'][n]].mean(0)


H = {h: junta(esq['bones'][h]['head']) for h in HUESOS}
T = {h: junta(esq['bones'][h]['tail']) for h in HUESOS}
PADRE = {h: esq['bones'][h]['parent'] for h in HUESOS}
# marco de la mano: eje de la palma
muneca = H['wrist.R']
a_ind, a_men = H['finger2-1.R'], H['finger5-1.R']
largo = (a_ind + a_men) / 2 - muneca
largo /= np.linalg.norm(largo)
lado = a_ind - a_men
lado -= largo * lado.dot(largo)
lado /= np.linalg.norm(lado)
palma = np.cross(largo, lado)  # normal; se orienta hacia la palma con el pulgar
if (T['finger1-3.R'] - muneca).dot(palma) < 0:
    palma = -palma


def rot(eje, ang):
    return trimesh.transformations.rotation_matrix(ang, eje)[:3, :3]


def pose(flex, abre=0.0, pulgar=(0.0, 0.0, 0.0), muneca_flex=0.0):
    """flex: por dedo (índice..meñique) tres ángulos; pulgar: oposición, flexión 2 y 3."""
    M = {}

    def global_(h):
        if h in M:
            return M[h]
        base = np.eye(4)
        if PADRE[h] in H:
            base = global_(PADRE[h])
        R = np.eye(3)
        if h.startswith('finger'):
            d, b = int(h[6]), int(h[8]) - 1
            eje_h = T[h] - H[h]
            eje_h /= np.linalg.norm(eje_h)
            if d == 1:
                ej = np.cross(eje_h, palma)
                ej /= np.linalg.norm(ej)
                R = rot(ej, pulgar[b]) if b else rot(largo, 0) @ rot(ej, pulgar[0] * .5) @ rot(largo, -np.sign(np.dot(np.cross(largo, lado), palma)) * pulgar[0])
            else:
                ej = np.cross(eje_h, palma)
                ej /= np.linalg.norm(ej)
                R = rot(ej, flex[d - 2][b])
                if b == 0:
                    R = rot(palma, abre * (d - 3.5) * np.sign(np.dot(np.cross(palma, largo), lado)) * -1) @ R
        elif h == 'wrist.R':
            ej = np.cross(largo, palma)
            R = rot(ej / np.linalg.norm(ej), muneca_flex)
        L = np.eye(4)
        L[:3, :3] = R
        L[:3, 3] = H[h] - R @ H[h]
        M[h] = base @ L
        return M[h]
    out = np.zeros_like(P0)
    Ph = np.c_[P0, np.ones(len(P0))]
    for k, h in enumerate(HUESOS):
        out += W0[:, k:k + 1] * (Ph @ global_(h).T)[:, :3]
    return out


r = np.radians
POSES = {
    'reposo': pose([r([12, 16, 8])] * 4, .04, r((10, 10, 8))),
    'copa': pose([r([30, 30, 18]), r([34, 32, 20]), r([36, 34, 20]), r([36, 34, 22])], .05, r((28, 14, 16))),
    'copa2': pose([r([38, 36, 24]), r([42, 40, 24]), r([44, 42, 26]), r([44, 40, 26])], .03, r((34, 20, 24))),
    'pinza': pose([r([46, 40, 22]), r([48, 44, 26]), r([54, 50, 30]), r([58, 54, 30])], .02, r((40, 16, 30))),
    'plana': pose([r([6, 8, 4])] * 4, .03, r((4, 6, 4))),
    'rueda': pose([r([14, 14, 6]), r([14, 16, 8]), r([16, 16, 8]), r([18, 18, 8])], .05, r((6, 8, 6)), r(-14)),
}
# marco local: origen en la muñeca, +Y hacia los dedos, +Z hacia la palma; escala a unidades de 10 cm
B = np.stack([np.cross(largo, palma), largo, palma])
esc = 1.86 / np.linalg.norm(T['finger3-3.R'] - muneca)
f0 = tri
poses = {}
for n, P in POSES.items():
    Q = (P - muneca) @ B.T * esc
    v, f = trimesh.remesh.subdivide_loop(Q, tri, iterations=2)
    poses[n] = v
    f0 = f
if np.linalg.det(B) < 0:
    f0 = f0[:, ::-1]
A = np.stack([poses[n] for n in poses]).astype(np.float32)
(RAIZ / 'public/modelos/mano.bin').write_bytes(A.tobytes())
(RAIZ / 'public/modelos/mano.json').write_text(json.dumps(dict(poses=list(poses), n=int(A.shape[1]), idx=f0.astype(int).ravel().tolist())))
print(A.shape, f0.shape, A.min((0, 1)), A.max((0, 1)))
