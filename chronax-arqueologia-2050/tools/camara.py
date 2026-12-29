"""Recorridos de cámara a 30 cps a partir de los cuadros clave con profundidad que rinde Blender.

Para cada cuadro se proyectan las claves vecinas sobre la vista nueva, se recupera la profundidad y se vuelve a muestrear
el color de cada clave comprobando la visibilidad (reproyección por profundidad).
"""
import json, math, os
from pathlib import Path
import cv2, numpy as np
from numba import njit
from exr import lee as _lee
R = Path(__file__).resolve().parent.parent; CLAVES = Path(os.environ.get("CLAVES", R / "cache/claves"))
def lee(f): r, a, z = _lee(f); return (r, z) if a is None or a.min() > .5 else (np.dstack([r, a]), z)
def suave(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def base(ojo, mira, fov, alto, ancho):
    o = np.array(ojo, float); f = np.array(mira, float) - o; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); n = np.linalg.norm(r); r = r / n if n > 1e-6 else np.array([1., 0, 0]); u = np.cross(r, f)
    foc = alto / 2 / math.tan(math.radians(fov) / 2)
    return np.concatenate([o, r, u, f, [foc, ancho / 2, alto / 2]])


@njit(fastmath=True, cache=True)
def salpica(z, K, T, Hh, Ww):
    """profundidad de la clave K vista desde T"""
    out = np.full((Hh, Ww), np.float32(1e9)); h, w = z.shape
    for y in range(h):
        b = -(y + .5 - K[14]) / K[12]
        for x in range(w):
            a = (x + .5 - K[13]) / K[12]; d = min(z[y, x], 1e6)
            px = K[0] + d * (K[9] + a * K[3] + b * K[6]) - T[0]; py = K[1] + d * (K[10] + a * K[4] + b * K[7]) - T[1]; pz = K[2] + d * (K[11] + a * K[5] + b * K[8]) - T[2]
            zt = px * T[9] + py * T[10] + pz * T[11]
            if zt < .02: continue
            q = T[12] / zt; u = T[13] + q * (px * T[3] + py * T[4] + pz * T[5]); v = T[14] - q * (px * T[6] + py * T[7] + pz * T[8])
            m = .62 * q * d / K[12]
            if m > 4: m = 4.
            x0 = int(math.floor(u - m + .5)); x1 = int(math.floor(u + m - .5)); y0 = int(math.floor(v - m + .5)); y1 = int(math.floor(v + m - .5))
            if x1 < x0: x1 = x0 = int(u)
            if y1 < y0: y1 = y0 = int(v)
            if x1 < 0 or y1 < 0 or x0 >= Ww or y0 >= Hh: continue
            for j in range(max(y0, 0), min(y1, Hh - 1) + 1):
                for i in range(max(x0, 0), min(x1, Ww - 1) + 1):
                    if zt < out[j, i]: out[j, i] = zt
    return out


@njit(fastmath=True, cache=True)
def tapa(d, n):
    """rellena huecos con el vecino más lejano"""
    h, w = d.shape
    for _ in range(n):
        falta = 0; s = d.copy()
        for y in range(h):
            for x in range(w):
                if d[y, x] >= 9e8:
                    m = 0.
                    for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                        if 0 <= j < h and 0 <= i < w and d[j, i] < 9e8 and d[j, i] > m: m = d[j, i]
                    if m > 0: s[y, x] = m
                    else: falta += 1
        d = s
        if falta == 0: break
    return d


@njit(fastmath=True, cache=True)
def muestrea(col, z, K, T, dep, peso, acc, dx, dy, tol, nit):
    """suma a acc el color de la clave K en los puntos visibles"""
    h, w = z.shape; Hh, Ww = dep.shape; nc = col.shape[2]
    for y in range(Hh):
        b = -(y + .5 - T[14]) / T[12]
        for x in range(Ww):
            a = (x + .5 - T[13]) / T[12]; d = min(dep[y, x], 1e6)
            px = T[0] + d * (T[9] + a * T[3] + b * T[6]) - K[0]; py = T[1] + d * (T[10] + a * T[4] + b * T[7]) - K[1]; pz = T[2] + d * (T[11] + a * T[5] + b * T[8]) - K[2]
            zt = px * K[9] + py * K[10] + pz * K[11]
            if zt < .02: continue
            q = K[12] / zt; u = K[13] + q * (px * K[3] + py * K[4] + pz * K[5]) - .5 + dx[y, x]; v = K[14] - q * (px * K[6] + py * K[7] + pz * K[8]) - .5 + dy[y, x]
            fu = -min(u, 0.) + max(u - (w - 1), 0.) - min(v, 0.) + max(v - (h - 1), 0.)
            u = min(max(u, 0.), w - 1.001); v = min(max(v, 0.), h - 1.001)
            i = int(u); j = int(v); p = u - i; r = v - j
            zz = z[int(v + .5), int(u + .5)]; e = abs(min(zz, 1e6) - zt) / zt
            g = peso * (nit[int(v + .5), int(u + .5)] if e < tol else (2e-5 * math.exp(-min(e, 20.)) if min(zz, 1e6) < zt else .002 * math.exp(-min(e / (1. + e), 20.)))) * math.exp(-fu * .5) + 1e-7
            if (e < tol or min(zz, 1e6) >= zt) and fu < 2.: acc[y, x, nc + 1] = 1.
            for c in range(nc):
                acc[y, x, c] += g * ((col[j, i, c] * (1 - p) + col[j, i + 1, c] * p) * (1 - r) + (col[j + 1, i, c] * (1 - p) + col[j + 1, i + 1, c] * p) * r)
            acc[y, x, nc] += g


def rellena(img, dep, mal):
    """zonas que ninguna clave ve (quedaban tapadas por un objeto cercano): se completan con el fondo que las rodea"""
    if mal.mean() < 2e-5: return img
    h, w = dep.shape; q = cv2.resize(dep, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST); q = cv2.resize(cv2.dilate(q, np.ones((21, 21), np.uint8)), (w, h), interpolation=cv2.INTER_NEAREST)
    g = (~mal & (dep > .84 * np.minimum(q, dep * 1e3))).astype(np.float32); g = cv2.erode(g, np.ones((3, 3), np.uint8)); g = np.maximum(g, 1e-3 * ~mal); P = [(img * g[..., None], g)]
    while min(P[-1][1].shape) > 24: P.append((cv2.pyrDown(P[-1][0]), cv2.pyrDown(P[-1][1])))
    x = P[-1][0] / (P[-1][1][..., None] + 1e-6); s = P[-1][1][..., None]
    for a, b in P[-2::-1]:
        x = cv2.resize(x, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_LINEAR); s = np.minimum(b * 4, 1)[..., None]; x = x * (1 - s) + a / (b[..., None] + 1e-6) * s
    m = cv2.GaussianBlur(cv2.dilate(mal.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.)[..., None]
    m = np.where((dep > .84 * np.minimum(q, dep * 1e3))[..., None] | mal[..., None], m, 0)
    return img * (1 - m) + x * m


def mundo(dep, T):
    h, w = dep.shape; x = ((np.arange(w, dtype=np.float32) + .5 - T[13]) / T[12])[None]; y = (-(np.arange(h, dtype=np.float32) + .5 - T[14]) / T[12])[:, None]
    d = np.minimum(dep, 1e6)
    return [(T[k] + d * (T[9 + k] + x * T[3 + k] + y * T[6 + k])).astype(np.float32) for k in range(3)]


class Toma:
    def __init__(s, nombre, apaga=False):
        s.apaga = apaga; s.d = CLAVES / nombre; s.j = json.load(open(s.d / "toma.json")); s.c = {}
    def cam(s, u, alto, ancho, sobra=1.):
        x = min(max(u, 0), 1) * 100; i = min(int(x), 99); t = x - i; a, b = s.j["ruta"][i], s.j["ruta"][i + 1]
        m = lambda p, q: (np.array(p) * (1 - t) + np.array(q) * t)
        return base(m(a["ojo"], b["ojo"]), m(a["mira"], b["mira"]), math.degrees(2 * math.atan(math.tan(math.radians(a["fov"] * (1 - t) + b["fov"] * t) / 2) * sobra)), alto, ancho)
    def clave(s, e, i):
        if (e, i) not in s.c:
            if len(s.c) > 5: s.c.pop(next(iter(s.c)))
            rgb, z = lee(s.d / f"{e or 'k'}_{i}.exr"); z = np.minimum(z, 1e6); rgb = np.minimum(rgb, 30)
            if s.apaga: rgb = np.where((z > 9e5)[..., None], np.float32(.035), rgb)  # sin halo de cielo entre las ruedas
            # en el borde de un objeto cercano el píxel del fondo ya trae parte de su color: pesa poco si otra clave lo ve limpio
            nit = np.where(cv2.erode(z, np.ones((3, 3), np.uint8)) < z * .93, np.float32(.004), np.float32(1))
            s.c[(e, i)] = (rgb, z, nit, s.cam(s.j["claves"][i], *z.shape, s.j.get("sobra", 1.)))
        return s.c[(e, i)]
    def vista(s, e, u, h, w, dx=None, dy=None, T=None):
        us = s.j["claves"]; T = s.cam(u, h, w) if T is None else T
        if len(us) == 1: usa = [(0, 1.)]
        else:
            i = min(max(int(np.searchsorted(us, u) - 1), 0), len(us) - 2); t = min(max((u - us[i]) / (us[i + 1] - us[i]), 0), 1); usa = [(i, 1 - t), (i + 1, t)]
        k = [(s.clave(e, i), p) for i, p in usa]; dep = None
        for (c, z, _, K), p in k:
            d = salpica(z, K, T, h, w); dep = d if dep is None else np.where(d < 9e8, np.where(dep < 9e8, np.where(np.abs(d - dep) < .02 * dep, d * p + dep * (1 - p) if p > .5 else dep * (1 - p) + d * p, np.minimum(d, dep)), d), dep)
        dep = tapa(dep.astype(np.float32), 60); m = (dep >= 9e8).astype(np.uint8)
        if m.any() and not m.all():  # esquinas que ninguna clave cubre: profundidad del punto visible más cercano
            lab = cv2.distanceTransformWithLabels(m, cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)[1]; v = np.zeros(lab.max() + 1, np.float32); v[lab[m == 0]] = dep[m == 0]; dep = np.where(m > 0, v[lab], dep)
        dep = np.minimum(dep, 1e6)
        z0 = np.zeros((h, w), np.float32); nc = k[0][0][0].shape[2]; acc = np.zeros((h, w, nc + 2), np.float32)
        for (c, z, nit, K), p in k: muestrea(c, z, K, T, dep, float(suave(p)) + .001, acc, z0 if dx is None else dx, z0 if dy is None else dy, .02, nit)
        return rellena(acc[..., :nc] / acc[..., nc:nc + 1], dep, acc[..., nc + 1] < .5), dep, T


def proyecta(P, T):
    q = P - T[:3]; z = q @ T[9:12]; f = T[12] / np.maximum(z, 1e-3)
    return T[13] + f * (q @ T[3:6]), T[14] - f * (q @ T[6:9]), z


