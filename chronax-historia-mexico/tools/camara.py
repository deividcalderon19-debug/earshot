"""Recorridos de cámara a 30 cps a partir de las claves con profundidad (Blender) o de una foto con mapa de profundidad.

Para cada cuadro se proyectan las claves vecinas sobre la vista nueva, se recupera la profundidad y se vuelve a muestrear
el color de cada clave comprobando la visibilidad. Encima van niebla por distancia, partículas, agua, transición entre
estados de la obra y etalonaje. Uso: python tools/camara.py [--previo] id [id …]   (planos de src/data/planos.json)
"""
import json, math, os, sys, time
from pathlib import Path
import cv2, numpy as np
from numba import njit
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hoja_claves import lee, tono

R = Path(__file__).resolve().parent.parent
CLAVES = Path(os.environ.get("CLAVES", R / "cache/claves")); PLANOS = Path(os.environ.get("PLANOS", R / "public/cache"))
W, H = 1080, 1920
cv2.setNumThreads(1)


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
    h, w = z.shape; Hh, Ww = dep.shape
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
            if (e < tol or min(zz, 1e6) >= zt) and fu < 2.: acc[y, x, 4] = 1.
            for c in range(3):
                acc[y, x, c] += g * ((col[j, i, c] * (1 - p) + col[j, i + 1, c] * p) * (1 - r) + (col[j + 1, i, c] * (1 - p) + col[j + 1, i + 1, c] * p) * r)
            acc[y, x, 3] += g


def rellena(img, dep, mal):
    """zonas que ninguna clave ve (quedaban tapadas por un objeto cercano): se completan con el fondo que las rodea"""
    if mal.mean() < 2e-5: return img
    h, w = dep.shape; q = cv2.resize(dep, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST); q = cv2.resize(cv2.dilate(q, np.ones((41, 41), np.uint8)), (w, h), interpolation=cv2.INTER_NEAREST)
    g = (~mal & (dep > .9 * np.minimum(q, dep * 1e3))).astype(np.float32); g = cv2.erode(g, np.ones((3, 3), np.uint8)); P = [(img * g[..., None], g)]
    while min(P[-1][1].shape) > 24: P.append((cv2.pyrDown(P[-1][0]), cv2.pyrDown(P[-1][1])))
    x = P[-1][0] / (P[-1][1][..., None] + 1e-6); s = P[-1][1][..., None]
    for a, b in P[-2::-1]:
        x = cv2.resize(x, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_LINEAR); s = np.minimum(b * 4, 1)[..., None]; x = x * (1 - s) + a / (b[..., None] + 1e-6) * s
    m = cv2.GaussianBlur(cv2.dilate(mal.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.)[..., None]
    m = np.where((dep > .9 * np.minimum(q, dep * 1e3))[..., None] | mal[..., None], m, 0)
    return img * (1 - m) + x * m


def mundo(dep, T):
    h, w = dep.shape; x = ((np.arange(w, dtype=np.float32) + .5 - T[13]) / T[12])[None]; y = (-(np.arange(h, dtype=np.float32) + .5 - T[14]) / T[12])[:, None]
    d = np.minimum(dep, 1e6)
    return [(T[k] + d * (T[9 + k] + x * T[3 + k] + y * T[6 + k])).astype(np.float32) for k in range(3)]


def suave(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def cz(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) ** 2.2


class Ruido:
    """campo de ruido suave que se desplaza"""
    def __init__(s, sem=1, n=512):
        r = np.random.default_rng(sem); a = np.zeros((n, n), np.float32)
        for k, p in ((4, 1), (8, .6), (16, .4), (32, .25), (64, .15)):
            q = r.random((k, k), np.float32); q = np.pad(q, 2, mode="wrap"); e = n // k; a += p * cv2.resize(q, None, fx=e, fy=e, interpolation=cv2.INTER_CUBIC)[2 * e:2 * e + n, 2 * e:2 * e + n]
        a -= a.min(); s.a = a / a.max(); s.n = n
    def __call__(s, u, v): return cv2.remap(s.a, (u % 1 * (s.n - 1)).astype(np.float32), (v % 1 * (s.n - 1)).astype(np.float32), cv2.INTER_LINEAR)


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
        z0 = np.zeros((h, w), np.float32); acc = np.zeros((h, w, 5), np.float32)
        for (c, z, nit, K), p in k: muestrea(c, z, K, T, dep, float(suave(p)) + .001, acc, z0 if dx is None else dx, z0 if dy is None else dy, .02, nit)
        return rellena(acc[..., :3] / acc[..., 3:4], dep, acc[..., 4] < .5), dep, T


def proyecta(P, T):
    q = P - T[:3]; z = q @ T[9:12]; f = T[12] / np.maximum(z, 1e-3)
    return T[13] + f * (q @ T[3:6]), T[14] - f * (q @ T[6:9]), z


def disco(img, dep, u, v, z, r, col, a, tex=None):
    """mota o voluta con prueba de profundidad, suma normal (alfa)"""
    h, w = dep.shape; x0, x1, y0, y1 = int(u - r), int(u + r) + 2, int(v - r), int(v + r) + 2
    X0, X1, Y0, Y1 = max(x0, 0), min(x1, w), max(y0, 0), min(y1, h)
    if X1 <= X0 or Y1 <= Y0 or r < .4: return
    yy, xx = np.mgrid[Y0:Y1, X0:X1]; d = np.hypot(xx - u, yy - v) / r; m = np.clip(1 - d, 0, 1) ** 1.6
    if tex is not None: m = m * cv2.resize(tex, (x1 - x0, y1 - y0))[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    m = m * a * np.clip((dep[Y0:Y1, X0:X1] - z) / (.02 * z + .3) + .5, 0, 1); m = m[..., None]
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - m) + col * m


ACTO = {1: dict(sat=1.0, gana=(1.03, 1.0, .94), sombra=(.0, .006, .006)), 2: dict(sat=.96, gana=(1.05, .99, .92), sombra=(.008, .002, .0)), 3: dict(sat=.9, gana=(1.0, 1.0, .99), sombra=(.0, .004, .014)),
        4: dict(sat=.62, gana=(1.07, 1.0, .88), sombra=(.012, .006, .0)), 5: dict(sat=.86, gana=(.98, 1.0, 1.01), sombra=(.0, .006, .012)), 6: dict(sat=.98, gana=(1.03, 1.0, .95), sombra=(.004, .004, .004))}
_v = None


def etalona(x, acto, exp=1.0, vin=.42, grano=.012, n=0, sat=None, bloom=.12):
    """x lineal → imagen final uint8"""
    global _v
    h, w = x.shape[:2]; g = ACTO[acto]
    if bloom:
        b = cv2.GaussianBlur(cv2.resize(np.maximum(x - .75, 0), (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), w / 160); x = x + bloom * cv2.resize(b, (w, h))
    y = tono(x * np.array(g["gana"], np.float32), exp); l = y @ np.array([.25, .62, .13], np.float32); s = g["sat"] if sat is None else sat
    y = l[..., None] + (y - l[..., None]) * s
    y = y + (np.clip(y, 0, 1) ** 2 * (3 - 2 * np.clip(y, 0, 1)) - y) * .28 + np.array(g["sombra"], np.float32) * (1 - l[..., None])
    if _v is None or _v.shape[:2] != (h, w):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); _v = (np.clip(np.hypot((xx / w - .5) * 1.15, (yy / h - .5) * 1.25) - .32, 0, 1) ** 1.5 * 2.2)[..., None]
    y = y * (1 - vin * _v)
    if grano:
        r = np.random.default_rng(n); q = r.standard_normal((h // 2, w // 2)).astype(np.float32); y = y + grano * cv2.resize(q, (w, h))[..., None] * (1.2 - l[..., None])
    return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)


def corre(p, previo=False, solo=None):
    """p: plano con tipo 'b' (Blender). solo: lista de fracciones 0..1 para hoja de revisión"""
    T = Toma(p["toma"]); TS = Toma(p["sujeto"], True) if p.get("sujeto") else None; n = p["n"]; o = p.get("fx", {}); acto = p.get("acto", 1); ss = p.get("ss", 1.4); w, h = (int(W * ss) // 2 * 2, int(H * ss) // 2 * 2) if not previo else (540, 960)
    fw, fh = (W, H) if not previo else (540, 960)
    est = o.get("est") or T.j["estados"]; rz = Ruido(3); r = np.random.default_rng(p.get("sem", 5)); d = PLANOS / p["id"]; d.mkdir(parents=True, exist_ok=True)
    niebla = o.get("niebla"); fcol = cz(o.get("fcol", "#D9CDB4")); a0, a1 = p.get("u", [0, 1])
    humo = [dict(p=np.array(q[:3], float), t=q[3] if len(q) > 3 else 1.) for q in o.get("humo", [])]
    vol = [rz(np.linspace(a, a + .22, 96)[None].repeat(96, 0), np.linspace(b, b + .22, 96)[:, None].repeat(96, 1)) for a, b in r.random((6, 2))]; vol = [np.clip((v - .3) * 2.2, 0, 1) for v in vol]
    mot = r.random((o.get("polvo", 60), 4)); ave = r.random((o.get("aves", 0), 4)); sal = []
    for k in (range(n) if solo is None else [int(q * (n - 1)) for q in solo]):
        f = d / f"{k:05d}.jpg"
        if solo is None and f.exists(): continue
        t = k / 30; x = k / max(n - 1, 1); x = x * .75 + .25 * float(suave(x)); u = a0 + (a1 - a0) * x
        dx = dy = ma = None
        if "agua" in o:
            _, dep, C = T.vista(est[-1], u, h, w); X, Y, Z = mundo(dep, C); m = ma = (np.abs(Z - o["agua"]) < o.get("agua_tol", .25)).astype(np.float32); e = o.get("agua_esc", 6.)
            onda = rz(X / e / 3 + t * .05, Y / e / 3 + t * .03) + .5 * rz(X / e / 1.3 - t * .06, Y / e / 1.3 + t * .04) - .75
            lejos = ma * np.clip((dep - o.get("agua_z", 120.)) / 260, 0, 1)
            amp = m * np.clip(C[12] * .05 * e / 6 / dep, .0, 5); dx = amp * (rz(X / e / 9 + t * .021, Y / e / 9 + t * .012) - .5) * 2.4; dy = amp * (rz(Y / e / 7 - t * .018, X / e / 8 + t * .02) - .5) * 3.4
        if len(est) == 1 or not o.get("paso"): img, dep, C = T.vista(est[0], u, h, w, dx, dy)
        else:
            b, db, C = T.vista(est[1], u, h, w, dx, dy); rv = o["paso"]; s = float(np.interp(k / n, [rv.get("t0", .2), rv.get("t1", .8)], [0, 1]))
            if s <= 0 and not rv.get("trazo"): img, dep, C = T.vista(est[0], u, h, w, dx, dy)
            elif s >= 1: img, dep = b, db
            else:
                a, da, C = T.vista(est[0], u, h, w, dx, dy); X, Y, Z = mundo(db, C); s2 = s * s * (3 - 2 * s) if rv.get("suave", 1) else s
                if rv["modo"] == "altura": c = Z; lo, hi = rv["z"]
                elif rv["modo"] == "radio": c = np.hypot(X - rv["c"][0], Y - rv["c"][1]); lo, hi = rv["r"]
                else: v = np.array(rv["dir"], float); c = X * v[0] + Y * v[1]; lo, hi = rv["r"]
                li = lo + (hi - lo) * s2; bd = rv.get("borde", (hi - lo) * .02); c = c + (rz(X / (bd * 22), Y / (bd * 22) + Z / (bd * 22)) - .5) * bd * 2
                m = np.clip((li - c) / bd + .5, 0, 1)[..., None]; img = a * (1 - m) + b * m; dep = np.where(m[..., 0] > .5, db, da)
                br = np.exp(-((c - li) / (bd * .9)) ** 2)[..., None] * (1 if s < 1 else 0)
                if rv["modo"] == "altura": br = br * cv2.GaussianBlur((np.abs(db - da) > .004 * da).astype(np.float32), (0, 0), 1.6 * h / 1920)[..., None]  # solo brilla la obra, no el suelo ni los cerros
                img = img + br * cz("#FFB648") * rv.get("brillo", 1.1) * min(1, (1 - s) * 8) * min(1, s * 10 if not rv.get("trazo") else 1)
                if rv.get("trazo"):
                    q = 1 / db; lap = np.abs(cv2.Laplacian(q.astype(np.float32), cv2.CV_32F, ksize=3)) / q; ln = np.clip(lap * 9 - .15, 0, 1); ln = cv2.GaussianBlur(ln, (0, 0), .8 * h / 1920)[..., None]; dif = (np.abs(db - da) > .01 * da)[..., None]
                    img = img * (1 - .25 * dif * (1 - m)) + ln * (1 - m) * dif * cz("#F0C878") * 1.3 * min(1, k / 12)
        if ma is not None and lejos.max() > 0:  # agua lejana: el oleaje rompe los reflejos y los deja en bandas horizontales
            z4 = (w // 4, h // 4); q = cv2.resize(np.float32(img) * ma[..., None], z4, interpolation=cv2.INTER_AREA); mq = cv2.resize(ma, z4, interpolation=cv2.INTER_AREA); s4 = (w / 4 * .045, 1.2 * h / 1920)
            q = cv2.GaussianBlur(q, (0, 0), sigmaX=s4[0], sigmaY=s4[1]) / (cv2.GaussianBlur(mq, (0, 0), sigmaX=s4[0], sigmaY=s4[1])[..., None] + 1e-4); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR) * (1 + .16 * onda[..., None] * np.clip(900 / np.maximum(dep, 1), 0, 1)[..., None])
            img = img * (1 - lejos[..., None]) + q * lejos[..., None]
        if TS is not None:  # vehículo en marcha: va en su propia toma, con la cámara trasladada, y se funde por profundidad
            si, sd, CS = TS.vista("", u, h, w); sm = ((sd < 9e5) & (sd < dep + .4)).astype(np.float32); sm = np.clip(cv2.GaussianBlur(sm, (0, 0), .7) * 1.7 - .55, 0, 1)
            img = img * (1 - sm[..., None]) + si * sm[..., None]; dep = np.where(sm > .5, sd, dep)
        cielo_ = dep > 9e5
        if niebla:
            fg = 1 - np.exp(-(np.maximum(dep - o.get("niebla0", 0), 0) / niebla) ** o.get("niebla_p", 1.3)); yy = (C[14] - np.arange(h, dtype=np.float32) - .5) / C[12]; ele = yy * C[8] / 1. + C[11]
            fg = np.where(cielo_, np.exp(-np.clip(ele, 0, 1) * o.get("cielo_p", 5.))[:, None] * .9, fg * o.get("fmax", .92))[..., None]; img = img * (1 - fg) + fcol * o.get("fluz", 1.) * fg
        for q in humo:
            nn = 26
            for j in range(nn):
                e = (j / nn + t * .035) % 1; ps = q["p"] + np.array([e * 9 + math.sin(e * 7 + j) * 1.2, e * 3 + math.cos(e * 5 + j * 2), e * 16]) * q["t"]; uu, vv, zz = proyecta(ps[None], C)
                if zz[0] > 1: disco(img, dep, uu[0], vv[0], zz[0], C[12] * (.8 + e * 4.2) * q["t"] / zz[0], cz(o.get("hcol", "#CFC4B2")) * o.get("fluz", 1.), .30 * (1 - e) ** 1.1 * min(1, e * 9), vol[j % 6])
        for q in o.get("vapor", []) if TS is not None else []:
            for j in range(46):
                e = (j / 46 + t * .22) % 1; ps = np.array(q[:3], float) + np.array([-e * 34, math.sin(e * 6 + j) * 1.4, 1.2 + 7.5 * e ** .6 + math.cos(j * 2.1) * .7 * e]) * q[3]; uu, vv, zz = proyecta(ps[None], CS)
                if zz[0] > 1: disco(img, dep, uu[0], vv[0], zz[0], C[12] * (.5 + e * 4.4) * q[3] / zz[0], cz(o.get("hcol", "#D9D4CB")) * o.get("fluz", 1.), .55 * (1 - e) ** 1.2 * min(1, e * 14), vol[j % 6])
        for q in ave:
            uu = ((q[0] + t * .018 * (1 + q[2]) * (1 if q[3] > .5 else -1)) % 1.2 - .1) * w; vv = (.12 + q[1] * .26 + .01 * math.sin(t * 1.3 + q[2] * 9)) * h; L = (5 + 6 * q[2]) * w / 1080; al = math.sin(t * 7 * (1 + .4 * q[2]) + q[3] * 20) * .5
            if dep[int(np.clip(vv, 0, h - 1)), int(np.clip(uu, 0, w - 1))] > 9e5:
                pts = np.array([[uu - L, vv - L * al], [uu, vv], [uu + L, vv - L * al]], np.float32); tmp = np.ascontiguousarray(img); cv2.polylines(tmp, [np.int32(pts * 8)], False, (.09, .08, .07), max(1, int(1.6 * w / 1080)), cv2.LINE_AA, 3); img = tmp
        for q in mot:
            uu = ((q[0] + .012 * t * (1 + q[2]) + .01 * math.sin(t * .7 + q[3] * 30)) % 1) * w; vv = ((q[1] - .008 * t * (1 + q[3])) % 1) * h; rr = (1.2 + 5 * q[2] ** 3) * w / 1080
            disco(img, dep, uu, vv, .01, rr, cz(o.get("pcol", "#FFE7BC")) * 1.2, .16 + .3 * q[3] * (.5 + .5 * math.sin(t * 1.1 + q[0] * 40)))
        if (h, w) != (fh, fw): img = cv2.resize(img, (fw, fh), interpolation=cv2.INTER_AREA)
        s8 = etalona(img.astype(np.float32), acto, o.get("exp", 1.0), o.get("vin", .42), 0 if previo else .012, k, o.get("sat"), o.get("bloom", .12)); 
        if not previo: s8 = np.clip(s8 + .35 * (s8.astype(np.float32) - cv2.GaussianBlur(s8, (0, 0), 1.2)), 0, 255).astype(np.uint8)
        if solo is not None: sal.append(s8); continue
        cv2.imwrite(str(f) + ".tmp.jpg", s8[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92]); os.replace(str(f) + ".tmp.jpg", f)
    return sal


if __name__ == "__main__":
    P = {p["id"]: p for p in json.load(open(R / "src/data/planos.json"))["planos"]}
    for i in [a for a in sys.argv[1:] if not a.startswith("--")]:
        t = time.time(); corre(P[i]); print(i, P[i]["n"], f"{time.time() - t:.0f}s", flush=True)
