"""Texturas procedurales originales: papel, papel oscuro, suelo y grano de película.

Uso: python tools/texturas.py   ->  public/tex/*.jpg|png
Todo se genera con ruido determinista (semilla fija); no se usa material de terceros.
"""
import numpy as np
from PIL import Image, ImageFilter
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "public" / "tex"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(38)

def fbm(h, w, octaves=6, base=4, persist=0.55, seed=0):
    r = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        gh, gw = base * 2 ** o, int(base * 2 ** o * w / h) + 1
        g = r.random((gh + 1, gw + 1)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += np.asarray(im, np.float32) / 255 * amp
        tot += amp; amp *= persist
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)

def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def paper(w, h, base, seed, stain="#59412E", fibers=True, contrast=0.07):
    n = fbm(h, w, 7, 3, 0.6, seed)
    fine = np.asarray(Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    lum = 1 + (n - 0.5) * contrast + (fine - 0.5) * 0.05
    img = hexrgb(base)[None, None, :] * lum[..., None]
    # manchas suaves
    s = fbm(h, w, 4, 2, 0.5, seed + 7)
    m = np.clip((s - 0.62) * 4, 0, 1)[..., None] * 0.10
    img = img * (1 - m) + hexrgb(stain)[None, None, :] * m
    if fibers:
        fib = Image.new("L", (w, h), 0)
        from PIL import ImageDraw
        d = ImageDraw.Draw(fib)
        for _ in range(int(w * h / 2500)):
            x, y = rng.random() * w, rng.random() * h
            a = rng.random() * np.pi; L = 6 + rng.random() * 26
            d.line([(x, y), (x + np.cos(a) * L, y + np.sin(a) * L)], fill=int(40 + rng.random() * 60), width=1)
        fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.6)), np.float32)[..., None] / 255
        img = img * (1 - fib * 0.18) + 255 * fib * 0.06
    # bordes ligeramente más oscuros
    yy, xx = np.mgrid[0:h, 0:w]
    v = ((xx / w - 0.5) ** 2 * 1.6 + (yy / h - 0.5) ** 2) ** 0.5
    img *= (1 - np.clip(v - 0.35, 0, 1) * 0.35)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

paper(1080, 1920, "#E9DFC6", 1).save(OUT / "papel.jpg", quality=90)
paper(1080, 1920, "#1C1A18", 2, stain="#59412E", contrast=0.25).save(OUT / "papel-oscuro.jpg", quality=90)
paper(1400, 900, "#E3D6B8", 3).save(OUT / "papel-ancho.jpg", quality=90)

# Suelo visto de lado: franja con borde superior irregular y terrones
W, H = 2200, 900
n = fbm(H, W, 7, 3, 0.62, 11)
base = hexrgb("#59412E")
img = base[None, None, :] * (0.55 + n[..., None] * 0.7)
grit = rng.random((H, W)).astype(np.float32)
img *= (0.85 + grit[..., None] * 0.3)
# terrones y piedrecillas
from PIL import ImageDraw
pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(pil)
for _ in range(2600):
    x, y = rng.random() * W, 40 + rng.random() ** 0.8 * H
    r = 1.5 + rng.random() ** 3 * 14
    c = (base * (0.45 + rng.random() * 0.9)).astype(int)
    d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=tuple(int(v) for v in c))
    if r > 6:
        d.ellipse([x - r * 0.5, y - r * 0.6, x + r * 0.2, y - r * 0.1], fill=tuple(int(min(255, v * 1.35)) for v in c))
pil = pil.filter(ImageFilter.GaussianBlur(0.8))
# borde superior irregular (alfa)
edge = fbm(1, W, 6, 2, 0.6, 21)[0]
top = (60 + (edge - 0.5) * 70).astype(int)
alpha = np.zeros((H, W), np.uint8)
for x in range(W):
    alpha[top[x]:, x] = 255
alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(1.2)))
# sombra hacia abajo (más oscuro con la profundidad)
arr = np.asarray(pil, np.float32)
depth = np.clip((np.arange(H)[:, None] - 60) / H, 0, 1)
arr *= (1 - depth * 0.55)[..., None]
rgba = np.dstack([np.clip(arr, 0, 255).astype(np.uint8), alpha])
Image.fromarray(rgba, "RGBA").save(OUT / "suelo.png", optimize=True)

# Grano de película: 8 cuadros en escala de grises centrados en 128 (para mezcla overlay)
for i in range(8):
    g = rng.normal(128, 38, (960, 540)).astype(np.float32)
    gi = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.55))
    gi.save(OUT / f"grano-{i}.png", optimize=True)
print("ok")
