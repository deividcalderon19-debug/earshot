"""Texturas de la sala y de los documentos, generadas por ruido: muro, papel, mesa y máscaras de tinta."""
from pathlib import Path
import cv2, numpy as np
D = Path(__file__).resolve().parent.parent / "public/tex"; (D / "tinta").mkdir(parents=True, exist_ok=True); r = np.random.default_rng(11)
def ruido(h, w, esc, oct=5, ax=1.0, sem=0):
    q = np.random.default_rng(sem); a = np.zeros((h, w), np.float32); p = 1; s = 0
    for k in range(oct):
        n = (max(2, int(h / esc * 2 ** k) + 2), max(2, int(w / esc / ax * 2 ** k) + 2)); a += p * cv2.resize(q.random(n, np.float32), (w, h), interpolation=cv2.INTER_CUBIC); s += p; p *= .55
    a /= s; a -= a.min(); return a / a.max()
def g(n, x, q=90): cv2.imwrite(str(D / n), np.clip(x[..., ::-1] * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
def tono(v, a, b): c = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32); return c(a) + (c(b) - c(a)) * v[..., None]
H, W = 1920, 1080; y, x = np.mgrid[0:H, 0:W].astype(np.float32)
def relieve(v, f): gx = cv2.Sobel(v, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(v, cv2.CV_32F, 0, 1, ksize=3); return 1 + f * (gx + gy)
foco = np.exp(-(((x / W - .5) / .62) ** 2 + ((y / H - .36) / .42) ** 2))
v = ruido(H, W, 420, 6, sem=2); f = ruido(H, W, 26, 4, sem=3)
for n, a, b in (("muro", "#15110D", "#4A3D2E"), ("muro2", "#0C1210", "#2E4038"), ("muro3", "#0D1115", "#2F3C46")):
    m = tono(.45 * v + .2 * f, a, b) * relieve(.6 * v + .4 * f, 1.1)[..., None] * (.34 + 1.05 * foco)[..., None]; g(f"{n}.jpg", m + r.normal(0, .008, (H, W, 1)).astype(np.float32))
h, w = 1400, 1000; Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
for n, s, a, b in (("papel", 5, "#CDB88C", "#EFE2C2"), ("papel2", 9, "#D8CBAA", "#F1E8D2")):
    v = ruido(h, w, 380, 6, sem=s); fi = ruido(h, w, 9, 3, 3.5, sem=s + 1); m = tono(np.clip(.72 * v + .35 * fi, 0, 1), a, b); bo = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); bo = bo + 60 * (ruido(h, w, 160, 5, sem=s + 2) - .5); m *= (1 - .42 * np.exp(-np.clip(bo, 0, None) / 38))[..., None]
    man = np.clip((ruido(h, w, 300, 5, sem=s + 3) - .66) * 5, 0, 1); m *= (1 - .13 * man)[..., None]; g(f"{n}.jpg", m * relieve(fi, .11)[..., None])
v = ruido(H, W, 300, 6, .12, sem=21); vet = .5 + .5 * np.sin((x / 26 + v * 9) * 1.0); tab = (np.floor(x / 216) % 3) * .08; m = tono(np.clip(.35 * v + .28 * vet + tab, 0, 1), "#1B110A", "#5C3C24") * (.35 + .95 * foco)[..., None]; m *= (1 - .7 * np.exp(-((x % 216) / 2.2) ** 2))[..., None]; g("mesa.jpg", m)
# tinta que se extiende: 14 máscaras con transparencia
h, w = 480, 270; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); n = ruido(h, w, 120, 6, sem=31); d = np.hypot((X / w - .42) * .8, (Y / h - .45) * 1.25); c = d * .85 + (n - .5) * .75; c = (c - c.min()) / (c.max() - c.min())
for k in range(14):
    u = (k + 1) / 14; a = np.clip((u * 1.12 - c) / .07, 0, 1); o = np.zeros((h, w, 4), np.uint8); o[..., :3] = 255; o[..., 3] = (a * 255).astype(np.uint8); cv2.imwrite(str(D / f"tinta/{k:02d}.png"), o)
