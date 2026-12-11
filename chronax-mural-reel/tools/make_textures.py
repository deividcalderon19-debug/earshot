"""Genera texturas originales: estuco de cal, piedra, grano de película y mapas de crecimiento del pigmento."""
import pathlib
import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEX = ROOT / "public/tex"; TEX.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(16)  # semilla fija: el resultado es reproducible

def value_noise(w, h, cells, rng):
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0

def fbm(w, h, base=4, octaves=6, gain=0.55, rng=rng):
    out = np.zeros((h, w), np.float32); amp = 1.0; total = 0.0
    for o in range(octaves):
        c = base * 2 ** o
        out += amp * value_noise(w, h, (c, max(1, int(c * h / w))), rng); total += amp; amp *= gain
    out /= total
    return (out - out.min()) / (out.max() - out.min() + 1e-6)

W, H = 1200, 2134  # algo mayor que 1080×1920 para poder moverla

# Estuco de cal: blanco cálido, manchas suaves, poro fino y huellas de llana
n1 = fbm(W, H, 3, 6); n2 = fbm(W, H, 24, 3)
speck = (rng.random((H, W)) > 0.996).astype(np.float32)
speck = np.asarray(Image.fromarray((speck * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
trowel = fbm(W, H // 6 + 1, 2, 4).repeat(6, axis=0)[:H]
lum = 0.86 + 0.07 * (n1 - 0.5) + 0.035 * (n2 - 0.5) + 0.03 * (trowel - 0.5) - 0.18 * speck
base = np.array([237, 228, 211], np.float32) / 255
warm = np.array([226, 205, 178], np.float32) / 255
mix = np.clip((n1 - 0.55) * 2.2, 0, 1)[..., None]
rgb = (base * (1 - mix) + warm * mix) * lum[..., None] / 0.86
Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(TEX / "stucco.jpg", quality=90)

# Piedra oscura (fondo de títulos): carbón con veta y poro
s1 = fbm(W, H, 5, 7, 0.6); s2 = fbm(W, H, 40, 2)
pores = (rng.random((H, W)) > 0.985).astype(np.float32)
lum = 0.11 + 0.05 * s1 + 0.025 * s2 - 0.04 * pores
rgb = np.stack([lum * 1.04, lum * 0.98, lum * 0.92], -1)
Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(TEX / "stone_dark.jpg", quality=90)

# Grano de película: 8 cuadros de ruido gris medio
for i in range(8):
    g = rng.normal(0.5, 0.16, (960, 540)).clip(0, 1)
    Image.fromarray((g * 255).astype(np.uint8)).save(TEX / f"grain_{i}.png", optimize=True)

def equalize(x):
    """Reparte los valores para que el umbral t revele una fracción t del área."""
    flat = x.ravel(); order = flat.argsort(); ranks = np.empty_like(order); ranks[order] = np.arange(flat.size)
    return (ranks / (flat.size - 1)).reshape(x.shape).astype(np.float32)

def growth(seeds, w=540, h=960, warp=0.32, rough=0.22, seed=0):
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wx = (fbm(w, h, 3, 5, rng=r) - 0.5) * warp * w; wy = (fbm(w, h, 3, 5, rng=r) - 0.5) * warp * h
    d = np.full((h, w), 1e9, np.float32)
    for (sx, sy, sr) in seeds:
        d = np.minimum(d, np.hypot(xx + wx - sx * w, yy + wy - sy * h) / (sr * w))
    d = d + rough * (fbm(w, h, 12, 4, rng=r) - 0.5) * 2
    return equalize(d)

maps = {
    "growth_a": [(0.25, 0.30, 1.0), (0.78, 0.62, 0.8), (0.40, 0.86, 0.7)],
    "growth_b": [(0.85, 0.15, 1.0), (0.12, 0.55, 0.9), (0.6, 0.95, 0.8)],
    "growth_c": [(0.5, 0.5, 1.0)],
    "growth_d": [(0.05, 0.1, 1.0), (0.95, 0.9, 1.0)],
}
for k, (name, seeds) in enumerate(maps.items()):
    g = growth(seeds, seed=100 + k)
    Image.fromarray((g * 255).astype(np.uint8)).save(TEX / f"{name}.png", optimize=True)

# Pincelada horizontal: avanza de izquierda a derecha con bordes irregulares (para la escena de técnica)
w, h = 540, 960
r = np.random.default_rng(7)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
g = xx / w + 0.18 * (fbm(w, h, 2, 5, rng=r) - 0.5) + 0.06 * (fbm(w, h, 30, 2, rng=r) - 0.5)
Image.fromarray((equalize(g) * 255).astype(np.uint8)).save(TEX / "growth_brush.png", optimize=True)

# Mapa de fibras para que el pigmento se vea granulado sobre la cal
fib = fbm(540, 960, 60, 3, rng=r)
Image.fromarray((fib * 255).astype(np.uint8)).save(TEX / "pigment_grain.png", optimize=True)
print("texturas listas:", sorted(p.name for p in TEX.iterdir()))
