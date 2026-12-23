"""Mapa físico de Mesoamérica a partir del relieve abierto Terrain Tiles (AWS Open Data, z = 8).

Escribe public/tex/mapa.jpg, mapa_h.png (alturas 0-5400 m) y src/data/mapa.json (proyección Mercator).
"""
import io, json, math, pathlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; CACHE = R / "fuentes/mapa/teselas"; CACHE.mkdir(parents=True, exist_ok=True)
Z, LON0, LON1, LAT0, LAT1 = 8, -106.5, -84.5, 12.2, 23.8
N = 256 * 2 ** Z
px = lambda lon, lat: ((lon + 180) / 360 * N, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * N)
(x0, y0), (x1, y1) = px(LON0, LAT1), px(LON1, LAT0)
tx = range(int(x0 // 256), int(x1 // 256) + 1); ty = range(int(y0 // 256), int(y1 // 256) + 1)
def baja(xy):
    p = CACHE / f"{Z}_{xy[0]}_{xy[1]}.png"
    for _ in range(4):
        if p.exists(): break
        try: p.write_bytes(urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{xy[0]}/{xy[1]}.png", timeout=20).read())
        except Exception as e: err = e
    a = cv2.imread(str(p))[..., ::-1].astype(np.float32); return xy, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
M = np.zeros((len(ty) * 256, len(tx) * 256), np.float32)
with ThreadPoolExecutor(12) as ex:
    for (x, y), a in ex.map(baja, [(x, y) for y in ty for x in tx]): M[(y - ty[0]) * 256:(y - ty[0] + 1) * 256, (x - tx[0]) * 256:(x - tx[0] + 1) * 256] = a
ox, oy = round(x0 - tx[0] * 256), round(y0 - ty[0] * 256); z = M[oy:oy + round(y1 - y0), ox:ox + round(x1 - x0)]; h, w = z.shape
n_, lab, st, _ = cv2.connectedComponentsWithStats((z > .5).astype(np.uint8)); z = np.where((z > .5) & (st[lab, 4] < 700), -20, np.minimum(z, 5700)).astype(np.float32)   # quita arrecifes sueltos y picos espurios
cx, cy = px(-85.7, 20.9); z[:int(cy - y0), int(cx - x0):] = np.minimum(z[:int(cy - y0), int(cx - x0):], -400)   # el extremo de Cuba queda fuera del encuadre
tierra = cv2.GaussianBlur((z > .5).astype(np.float32), (0, 0), 1.1)
def sombra(s, k):
    zs = cv2.GaussianBlur(z, (0, 0), s); gx, gy = cv2.Sobel(zs, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(zs, cv2.CV_32F, 0, 1) / 8
    n = np.dstack([-gx * k / 580, -gy * k / 580, np.ones_like(z)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-.62, -.62, .48]); L /= np.linalg.norm(L); return np.clip((n * L).sum(2), 0, 1) / L[2]
sm = .6 * sombra(.9, 2.6) + .4 * sombra(5, 6)
par = [(0, (46, 76, 61)), (200, (58, 84, 60)), (900, (100, 90, 58)), (1700, (146, 104, 60)), (2500, (164, 104, 66)), (3600, (186, 138, 98)), (5400, (232, 216, 190))]
c = np.dstack([np.interp(z, [p[0] for p in par], [p[1][i] for p in par]) for i in range(3)]) * (0.3 + 0.7 * sm[..., None])
agua = (z <= .5).astype(np.uint8); costa = np.exp(-cv2.distanceTransform(agua, cv2.DIST_L2, 5) / 26); hondo = np.clip(-cv2.GaussianBlur(z, (0, 0), 4) / 4000, 0, 1)
mar = np.array([12, 21, 24]) * (1 - .45 * hondo[..., None]) + costa[..., None] * np.array([12, 34, 32]); rng = np.random.default_rng(3)
out = mar * (1 - tierra[..., None]) + c * tierra[..., None]; out *= 1 + .05 * cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), 1)[..., None] * 3
cv2.imwrite(str(R / "public/tex/mapa.jpg"), np.clip(out[..., ::-1], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
hh = cv2.resize(np.clip(cv2.GaussianBlur(z, (0, 0), 3), 0, None), (w // 6, h // 6), interpolation=cv2.INTER_AREA); cv2.imwrite(str(R / "public/tex/mapa_h.png"), np.clip(hh / 5400 * 255, 0, 255).astype(np.uint8))
(R / "src/data/mapa.json").write_text(json.dumps(dict(n=N, x0=x0, y0=y0, w=w, h=h))); print(w, h, z.min(), z.max())
