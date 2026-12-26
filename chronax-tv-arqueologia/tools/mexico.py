"""Mapa físico de México a partir de los mosaicos públicos de elevación (Terrarium, AWS Open Data). Escribe public/tex/mapa.jpg, mapa_h.png y src/data/mapa.json."""
import json, math, pathlib
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np, requests
R = pathlib.Path(__file__).resolve().parent.parent; Z = 7; n = 2 ** Z
X = lambda lon: (lon + 180) / 360 * n
Y = lambda lat: (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
x0, x1, y0, y1 = int(X(-117.5)), int(X(-85.5)), int(Y(33.2)), int(Y(13.2))
def t(a):
    x, y = a; r = requests.get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png", timeout=30); i = cv2.imdecode(np.frombuffer(r.content, np.uint8), 1)[:, :, ::-1].astype(np.float32); return a, i[:, :, 0] * 256 + i[:, :, 1] + i[:, :, 2] / 256 - 32768
W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256; E = np.zeros((H, W), np.float32)
with ThreadPoolExecutor(8) as p:
    for (x, y), h in p.map(t, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]): E[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = h
T = np.maximum(E, 0); cv2.imwrite(str(R / "public/tex/mapa_h.png"), (cv2.resize(cv2.GaussianBlur(np.clip(T / 4800, 0, 1) ** .8, (0, 0), 1.6), (W // 3, H // 3), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8))
S = cv2.GaussianBlur(T, (0, 0), .9); gy, gx = np.gradient(S, 1150.0); N = np.dstack([-gx * 11, -gy * 11, np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2, keepdims=True); L = np.array([-.55, -.60, .58]); som = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
cot = np.array([0, 60, 400, 1100, 1900, 2600, 3400, 4600, 5600], np.float32); col = np.array([[96, 104, 66], [104, 108, 68], [122, 110, 68], [146, 118, 74], [154, 122, 80], [122, 100, 64], [104, 92, 72], [206, 196, 182], [240, 236, 228]], np.float32)
C = np.dstack([np.interp(T, cot, col[:, k]) for k in range(3)]); lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y0 * 256 + np.arange(H)) / (n * 256)))))[:, None]; lon = ((x0 * 256 + np.arange(W)) / (n * 256) * 360 - 180)[None, :]
verde = np.clip((22.5 - lat) / 5, 0, 1) * np.clip((lon + 98.5) / 5, 0, 1); C = C * (1 - .55 * verde[..., None]) + np.array([54, 82, 46]) * .55 * verde[..., None]; C *= (.30 + 1.05 * som[..., None])
mar = E <= 0; prof = np.clip(-E / 3500, 0, 1)[..., None]; M = np.array([30, 74, 78]) * (1 - prof) + np.array([9, 26, 34]) * prof; borde = cv2.GaussianBlur((~mar).astype(np.float32), (0, 0), 9)[..., None]; M = M + np.array([46, 62, 50]) * borde
C = np.where(mar[..., None], M, C); r = np.random.default_rng(5); C += cv2.GaussianBlur(r.normal(0, 1, E.shape).astype(np.float32), (0, 0), 1.1)[..., None] * 6
cv2.imwrite(str(R / "public/tex/mapa.jpg"), np.clip(C, 0, 255).astype(np.uint8)[:, :, ::-1], [1, 90]); json.dump(dict(n=n * 256, x0=x0 * 256, y0=y0 * 256, w=W, h=H), open(R / "src/data/mapa.json", "w")); print(W, H, open(R / "src/data/mapa.json").read())
