"""Relieves y capas de los mapas 3D.

Uso: python tools/mapas.py CARPETA_TESELAS CARPETA_NE [bases|capas|todo] [nombre…]
Salida: public/mapas/<base>.jpg (color con sombras), <base>.bin (alturas uint16) y capas/<capa>.png (R máscara, G orden de trazo, B borde o halo)
y src/data/mapas.json (dimensiones, puntos con altura).
"""
import json, math, sys
from pathlib import Path
import numpy as np
import shapefile
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import splev, splprep
from shapely.geometry import MultiPolygon, Point, Polygon, box, shape
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geografia as G
from teselas import BASES, rango

R = Path(__file__).resolve().parent.parent; T, NE = map(Path, sys.argv[1:3]); D = R / "public/mapas"; (D / "capas").mkdir(parents=True, exist_ok=True)
AN = 4096  # ancho de la textura de color
AC = 3072  # ancho de las capas
mlat = lambda la: np.log(np.tan(np.pi / 4 + np.radians(la) / 2))


class Base:
    def __init__(s, n): s.n = n; s.z, s.lo0, s.lo1, s.la0, s.la1 = BASES[n]; s.esfera = n == "mundo"; s.lo1 = 180 if s.esfera else s.lo1; s.la0, s.la1 = (-90, 90) if s.esfera else (s.la0, s.la1); s.asp = .5 if s.esfera else (mlat(s.la1) - mlat(s.la0)) / np.radians(s.lo1 - s.lo0)
    def xy(s, lo, la, w):
        h = round(w * s.asp); x = (np.asarray(lo) - s.lo0) / (s.lo1 - s.lo0) * w
        return x, ((90 - np.asarray(la)) / 180 * h if s.esfera else (mlat(s.la1) - mlat(np.asarray(la))) / (mlat(s.la1) - mlat(s.la0)) * h)
    def malla(s, w):
        h = round(w * s.asp); lo = s.lo0 + (np.arange(w) + .5) / w * (s.lo1 - s.lo0); v = (np.arange(h) + .5) / h
        return lo, 90 - 180 * v if s.esfera else np.degrees(2 * np.arctan(np.exp(mlat(s.la1) - v * (mlat(s.la1) - mlat(s.la0)))) - np.pi / 2)
    def alturas(s, w):
        q = rango(*BASES[s.n]); xs = sorted({a[1] for a in q}); ys = sorted({a[2] for a in q}); f = lambda x, y: (lambda a: a[..., 0] * 256. + a[..., 1] + a[..., 2] / 256 - 32768)(np.asarray(Image.open(T / f"{s.z}_{x}_{y}.png").convert("RGB")).astype(np.float32))
        H = np.concatenate([np.concatenate([f(x, y) for x in xs], 1) for y in ys], 0); N = 256 * 2 ** s.z; lo, la = s.malla(w); px = (lo + 180) / 360 * N - 256 * xs[0] - .5; py = (.5 - mlat(np.clip(la, -85, 85)) / (2 * np.pi)) * N - 256 * ys[0] - .5
        k = max(1, len(H) / len(py) if not s.esfera else 1); H = nd.gaussian_filter(H, .35 * k) if k > 1.3 else H
        return nd.map_coordinates(H, np.meshgrid(py, px, indexing="ij"), order=1, mode="nearest").astype(np.float32)


def rampa(v, paradas):
    x = [p[0] for p in paradas]; c = np.array([[int(p[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for p in paradas]) ** 2.2
    return np.stack([np.interp(v, x, c[:, k]) for k in range(3)], -1).astype(np.float32)


def base(n):
    b = Base(n); z = b.alturas(AN); H, W = z.shape; rng = np.random.default_rng(4); t = nd.gaussian_filter((z > .5).astype(np.float32), .8)
    km = (b.lo1 - b.lo0) * 111 * (1 if b.esfera else math.cos(math.radians((b.la0 + b.la1) / 2))) / W; ex = {"mundo": 14, "norte": 9, "mexico": 6, "meso": 4, "centro": 2.2, "europa": 9}[n]
    zz = np.where(z > 0, z, z * .3) / 1000 * ex / km; gy, gx = np.gradient(nd.gaussian_filter(zz, .7)); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); luz = np.zeros_like(zz)
    for a, p in ((315, .6), (270, .2), (0, .2)): r = math.radians(a); l = np.array([math.sin(r) * .72, -math.cos(r) * .72, .7]); luz += p * np.clip((-gx * l[0] - gy * l[1] + l[2]) * nz, 0, 1)
    so = np.zeros_like(zz); 
    for k in range(1, 26): so = np.maximum(so, nd.shift(zz, (k * .8, k * .8), order=1, mode="nearest")[:H, :W] - zz - k * .8)
    luz = luz * (1 - .5 * nd.gaussian_filter(np.clip(so * 1.6, 0, 1), 1)); hondo = zz - nd.gaussian_filter(zz, 14); ao = np.clip(1 + hondo * .05, .72, 1.12)
    gr = rng.normal(size=(H, W)).astype(np.float32); fib = nd.gaussian_filter(gr, (.6, 1.5)); fib /= fib.std(); nub = nd.zoom(nd.gaussian_filter(gr[: H // 8 + 1, : W // 8 + 1], 7), 8, order=1)[:H, :W]; nub /= nub.std()
    tie = rampa(np.clip(z, 0, 5200), [(0, "#A79C6C"), (180, "#B7A574"), (700, "#C5AC78"), (1500, "#BE9B66"), (2400, "#A67F52"), (3300, "#8E6C4A"), (4200, "#CDBEA4"), (5200, "#F2EADB")]); agu = rampa(np.clip(-z, 0, 6500), [(0, "#4E7F83"), (60, "#3E6D76"), (250, "#2E5966"), (1500, "#234857"), (3500, "#1A3849"), (6500, "#122A3B")])
    c = agu * (.72 + .36 * luz[..., None]) * (1 - t[..., None]) + tie * (.30 + 1.0 * luz * ao)[..., None] * t[..., None]
    for nv in (-200, -1000, -2000, -3000, -4000): d = np.abs(z - nv) / (np.hypot(*np.gradient(z)) + 1e-3); c += ((np.clip(1.1 - d, 0, 1) * .035 * (1 - t))[..., None] * np.array([.7, 1, 1.1], np.float32))
    cos = np.clip(1 - np.abs(t - .5) * 2, 0, 1); dm = nd.distance_transform_edt(t < .5); on = (np.exp(-dm / 9) * .55 + (np.abs(np.sin(dm / 7.5)) ** 14) * np.exp(-dm / 34) * .35) * (t < .5); c = c * (1 - .55 * cos[..., None]) + on[..., None] * np.array([.10, .17, .17], np.float32)
    c *= (1 + .022 * fib + .03 * nub)[..., None]; Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(D / f"{n}.jpg", quality=92)
    w = 1024 if b.esfera else 860; q = np.where((za := b.alturas(w)) > 0, za, 0 if not b.esfera else np.maximum(za, 0)); (D / f"{n}.bin").write_bytes((np.clip(nd.gaussian_filter(q, .6), 0, 6500) * 10).astype(np.uint16).tobytes()); print(n, W, H, q.shape, round(km, 2), "km/px")
    return dict(w=w, h=len(q), asp=round(b.asp, 5), lo0=b.lo0, lo1=b.lo1, la0=b.la0, la1=b.la1, esfera=b.esfera, kmpx=km)


def lee(n): r = shapefile.Reader(str(NE / n / n), encoding="utf-8"); return [(s.record.as_dict(), shape(s.shape.__geo_interface__)) for s in r.iterShapeRecords()]
_c = {}
def pais(*a3): _c.setdefault("p", {(d["ADM0_A3"]): g for d, g in lee("ne_10m_admin_0_countries")}); return unary_union([_c["p"][k].buffer(0) for k in a3])
def edo(*n, p="MEX"):
    if "e" not in _c: _c["e"] = [(d["adm0_a3"], (d["name"] or "").replace(" ", "_"), g.buffer(0)) for d, g in lee("ne_10m_admin_1_states_provinces") if d["adm0_a3"] in ("MEX", "USA")]
    L = [g for a, m, g in _c["e"] if a == p and m in n]; assert len(L) >= 1, n; return unary_union(L)


def raster(b, geom, w=AC):
    h = round(w * b.asp); im = Image.new("L", (w * 2, h * 2)); d = ImageDraw.Draw(im)
    for p in (geom.geoms if hasattr(geom, "geoms") else [geom]):
        if p.geom_type != "Polygon": continue
        for k, r in enumerate([p.exterior] + list(p.interiors)): x, y = b.xy(*np.array(r.coords)[:, :2].T, w * 2) if not b.esfera else (lambda q: (q[0], q[1]))(b.xy(*np.array(r.coords)[:, :2].T, w * 2)); d.polygon(list(zip(x, y)), fill=255 if k == 0 else 0)
    return np.asarray(im.resize((w, h), Image.BOX)).astype(np.float32) / 255


def guarda(n, m, o, e): Image.fromarray((np.clip(np.stack([m, o, e], -1), 0, 1) * 255 + .5).astype(np.uint8)).save(D / "capas" / f"{n}.png"); print("capa", n, flush=True)


def region(n, bn, geom, blur, orig, tierra=True):
    b = Base(bn); m = raster(b, geom); w = m.shape[1]; pp = w / (b.lo1 - b.lo0); s = max(.8, blur * pp)
    m = nd.gaussian_filter(m, s)
    if tierra: m *= nd.gaussian_filter((b.alturas(w) > .5).astype(np.float32), .8)
    lo, la = b.malla(w); X, Y = np.meshgrid(lo, la); r = np.random.default_rng(len(n)); ru = nd.zoom(nd.gaussian_filter(r.normal(size=(m.shape[0] // 16 + 2, w // 16 + 2)), 3), 16, order=1)[: m.shape[0], :w]; d = np.hypot((X - orig[0]) * np.cos(np.radians(Y)), Y - orig[1]); mx = np.percentile(d[m > .3], 99.5); o = np.clip(d / mx * .92 + ru / ru.std() * .02, 0, 1)
    gy, gx = np.gradient(nd.gaussian_filter(m, 1.2)); e = np.hypot(gx, gy); e = np.clip(e / (np.percentile(e[e > e.max() * .15], 80) + 1e-6), 0, 1); guarda(n, m, o, e)


def suave(pts, n=60):
    p = np.array(pts, float); 
    if len(p) < 3: t = np.linspace(0, 1, n)[:, None]; d = p[1] - p[0]; c = (p[0] + p[1]) / 2 + np.array([-d[1], d[0]]) * .12; return (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * c + t * t * p[1]
    k, _ = splprep(p.T, s=0, k=min(3, len(p) - 1)); u = np.linspace(0, 1, n * (len(p) - 1)); return np.stack(splev(u, k), 1)


def linea(n, bn, trazos, ancho, w=4096, curva=True, orden=None):
    """orden: todos los trazos avanzan a la vez, cada uno según su propia longitud"""
    b = Base(bn); h = round(w * b.asp); m = Image.new("L", (w * 2, h * 2)); o = np.full((h, w), 0, np.float32); pi_, po = [], []
    d = ImageDraw.Draw(m)
    for t in trazos:
        q = suave(t) if curva else np.array(t); x, y = b.xy(q[:, 0], q[:, 1], w); d.line(list(zip(x * 2, y * 2)), fill=255, width=round(ancho * 2), joint="curve"); L = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; s = np.linspace(0, L[-1], int(L[-1] / 1.5) + 2); pi_ += list(zip(np.interp(s, L, x), np.interp(s, L, y))); po += list(s / L[-1])
    from scipy.spatial import cKDTree
    m = np.asarray(m.resize((w, h), Image.BOX)).astype(np.float32) / 255; halo = nd.gaussian_filter(m, ancho * 2.2); halo /= halo.max(); yy, xx = np.nonzero(halo > .004); _, k = cKDTree(np.array(pi_)).query(np.stack([xx, yy], 1)); o[yy, xx] = np.array(po)[k] * .98 + .01; guarda(n, m, o, np.clip(halo * 1.2, 0, 1))


def contornos(n, bn, geoms, ancho, orig):
    """líneas de límites entre polígonos; aparecen desde «orig»"""
    b = Base(bn); w = 4096; h = round(w * b.asp); im = Image.new("L", (w * 2, h * 2)); d = ImageDraw.Draw(im); ext = unary_union(geoms).buffer(-.03)
    for g in geoms:
        L = g.simplify(.01).boundary.intersection(ext)
        for l in (L.geoms if hasattr(L, "geoms") else [L]):
            if l.geom_type == "LineString": x, y = b.xy(*np.array(l.coords)[:, :2].T, w * 2); d.line(list(zip(x, y)), fill=255, width=round(ancho * 2))
    m = np.asarray(im.resize((w, h), Image.BOX)).astype(np.float32) / 255; lo, la = b.malla(w); X, Y = np.meshgrid(lo, la); q = np.hypot((X - orig[0]) * .93, Y - orig[1]); guarda(n, m, np.clip(q / np.percentile(q[m > .3], 99.8) * .97, 0, 1), nd.gaussian_filter(m, 5))


def capas(solo):
    q = lambda n: not solo or n in solo
    for n, (b, t, a) in G.R.items():
        if q(n): linea(n, b, [G.g(x) for x in t], a)
    for n, (b, p, bl, o) in G.A.items():
        if q(n): region(n, b, Polygon(p), bl, o)
    if q("g_beringia"):
        b = Base("mundo"); w = AC; z = b.alturas(w); lo, la = b.malla(w); X, Y = np.meshgrid(lo, la); m = ((z > -120) & (z <= 0) & (Y > 53) & (Y < 74) & ((X > 160) | (X < -153))).astype(np.float32); m = nd.gaussian_filter(m, 1); gy, gx = np.gradient(m); guarda("g_beringia", m, np.clip(np.hypot(((X - 190 + 180) % 360 - 180) * .45, Y - 65) / 14, 0, 1), np.clip(np.hypot(gx, gy) * 4, 0, 1))
    mx = pais("MEX"); tx = edo("Texas", p="USA"); tierra = box(-128, -14, -58, 56); gad = Polygon(G.GILA).buffer(0).difference(mx).buffer(0); us = pais("USA")
    v1824 = unary_union([Polygon(G.ADAMS).intersection(us), tx, mx, gad]).buffer(.012).buffer(-.012); nue = Polygon(G.NUECES).buffer(0).intersection(tx); c1848 = v1824.difference(unary_union([mx, gad, tx])).buffer(-.004); ca = pais("GTM", "HND", "SLV", "NIC", "CRI")
    for n, b, g, bl, o in (("mx_1824", "norte", v1824, .03, (-99, 21)), ("mx_1848", "norte", unary_union([mx, gad]).buffer(.01), .03, (-101, 22)), ("mx_hoy_n", "norte", mx, .03, (-101, 22)), ("texas", "norte", tx.difference(nue), .05, (-96, 30)), ("disputa", "norte", nue, .12, (-98.5, 27)), ("cesion", "norte", c1848, .04, (-106, 34)), ("mesilla", "norte", gad.buffer(.01), .03, (-110, 32)), ("imperio", "norte", unary_union([v1824, ca]).buffer(.01), .04, (-99, 19.4)), ("centroam", "norte", ca, .04, (-90.5, 15)),
                           ("mx_mexico", "mexico", mx, .02, (-99.13, 19.43)), ("sonora", "mexico", edo("Sonora"), .04, (-110.3, 31)), ("veracruz_e", "mexico", edo("Veracruz"), .04, (-97.15, 18.8)), ("morelos_e", "mexico", edo("Morelos"), .05, (-99, 18.8)), ("chihuahua_e", "mexico", edo("Chihuahua"), .05, (-106.5, 31)), ("coahuila_e", "mexico", edo("Coahuila"), .05, (-101.4, 26.2)),
                           ("g_mx", "mundo", mx, .06, (-99, 19)), ("g_us", "mundo", us, .06, (-95, 39)), ("g_ca", "mundo", pais("CAN"), .06, (-79, 44)), ("g_potes", "mundo", unary_union([pais("GBR", "ESP"), pais("FRA").intersection(box(-6, 41, 10, 52))]), .06, (0, 46)),
                           ("francia", "europa", pais("FRA").intersection(box(-6, 41, 10, 52)), .15, (2.35, 48.86)), ("espana", "europa", pais("ESP").intersection(box(-10, 35.8, 5, 44)), .1, (-3.7, 40.4))):
        if q(n): region(n, b, g, bl, o)
    if q("intendencias"): contornos("intendencias", "mexico", [edo(*v.split()) if n != "México" else edo("México", "Distrito_Federal", "Hidalgo", "Morelos", "Querétaro", "Guerrero") for n, v in G.INTENDENCIAS.items()], 3, G.P["mexico"])
    if q("estados_1824"): contornos("estados_1824", "mexico", [edo(*[x for x in v.split() if x not in ("Distrito", "Federal")], *(["Distrito_Federal"] if n == "México" else [])) for n, v in G.ESTADOS_1824.items()], 3, G.P["mexico"])
    if q("estados_1824_n"): contornos("estados_1824_n", "norte", [edo(*[x for x in v.split() if x not in ("Distrito", "Federal")], *(["Distrito_Federal"] if n == "México" else [])) for n, v in G.ESTADOS_1824.items()], 2.4, G.P["mexico"])
    if q("estados_hoy"): contornos("estados_hoy", "mexico", [g for a, m, g in (_c.get("e") or (edo("Sonora"), _c["e"])[1]) if a == "MEX"], 2.2, G.P["mexico"])
    if q("rios"):
        b = Base("norte"); L = [g for d, g in lee("ne_10m_rivers_lake_centerlines") if g.intersects(tierra) and (d.get("scalerank") or 9) <= 6]; tz = [np.array(l.coords)[:, :2] for g in L for l in (g.geoms if hasattr(g, "geoms") else [g])]; linea("rios", "norte", tz, 1.6, curva=False)


if __name__ == "__main__":
    que = sys.argv[3] if len(sys.argv) > 3 else "todo"; solo = set(sys.argv[4:]); js = R / "src/data/mapas.json"; J = json.loads(js.read_text()) if js.exists() else {}
    if que in ("bases", "todo"): J.update({n: base(n) for n in BASES if not solo or n in solo})
    if que in ("capas", "todo"): capas(solo)
    if que == "bases" or que == "todo": js.write_text(json.dumps(J, indent=1))
