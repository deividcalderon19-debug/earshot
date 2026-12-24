"""Ruido, texturas y utilidades de malla para los modelos de barro. Todo es determinista (semillas fijas)."""
import numpy as np
from PIL import Image


def ruido(h, w, escala, seed, beta=2.0, aniso=(1.0, 1.0)):
    """Ruido espectral repetible en ambos ejes, normalizado a media 0 y desviación 1.
    `escala` es el tamaño aproximado (px) de los rasgos mayores; `aniso` estira en (y, x)."""
    r = np.random.default_rng(seed)
    fy = np.fft.fftfreq(h)[:, None] * aniso[0]
    fx = np.fft.rfftfreq(w)[None, :] * aniso[1]
    f = np.sqrt(fy ** 2 + fx ** 2)
    f0 = 1.0 / escala
    amp = 1.0 / (1.0 + (f / f0) ** 2) ** (beta / 2)
    amp[0, 0] = 0
    esp = np.fft.rfft2(r.standard_normal((h, w)).astype(np.float32)) * amp
    x = np.fft.irfft2(esp, s=(h, w)).astype(np.float32)
    return (x - x.mean()) / (x.std() + 1e-9)


def suave(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hexa(s):
    s = s.lstrip('#')
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def mezcla(a, b, k):
    return a * (1 - k[..., None]) + b * k[..., None]


def rasgunos(h, w, n, seed, largo=(40, 260), ancho=1, horizontal=0.0):
    """Máscara de rayones finos de uso."""
    from PIL import ImageDraw
    r = np.random.default_rng(seed)
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        L = r.uniform(*largo)
        a = r.normal(0, 0.25) if r.random() < horizontal else r.uniform(0, np.pi)
        x, y = r.uniform(0, w), r.uniform(0, h)
        cur = r.normal(0, 0.004)
        pts = []
        for k in range(12):
            pts.append((x, y))
            x += np.cos(a) * L / 12
            y += np.sin(a) * L / 12
            a += cur * L / 12
        d.line(pts, fill=int(r.uniform(60, 255)), width=ancho)
    return np.asarray(im, np.float32) / 255


def normales(alt, fuerza):
    """Mapa de normales (tangente, +Y arriba) a partir de una altura en px; repetible."""
    dx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * 0.5 * fuerza
    dy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) * 0.5 * fuerza
    n = np.stack([-dx, dy, np.ones_like(alt)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def guarda(ruta, arr, calidad=92):
    a = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(a).save(ruta, quality=calidad, subsampling=0) if str(ruta).endswith('.jpg') else Image.fromarray(a).save(ruta, optimize=True)


def superficie(h, w, color, seed, pulido=0.45, manchas=0.5, grano=0.5, desgaste=0.35, estrias=0.4, claro=None, oscuro=None):
    """Barro cocido: color base con nubes de cocción, desgrasante, estrías de alisado y desgaste.
    Devuelve color (h,w,3), altura (h,w) en px y rugosidad (h,w)."""
    c = hexa(color)
    claro = hexa(claro) if claro else np.clip(c * 1.35 + 0.05, 0, 1)
    oscuro = hexa(oscuro) if oscuro else c * 0.32
    e = w / 2048
    n1 = ruido(h, w, 700 * e, seed)
    n2 = ruido(h, w, 160 * e, seed + 1)
    n3 = ruido(h, w, 26 * e, seed + 2, 1.6)
    n4 = ruido(h, w, 5 * e, seed + 3, 1.2)
    est = ruido(h, w, 14 * e, seed + 4, 1.6, aniso=(1.0, 14.0))
    col = np.broadcast_to(c, (h, w, 3)).astype(np.float32).copy()
    col = mezcla(col, claro, np.clip(0.20 + 0.16 * n2 + 0.10 * n3, 0, 0.7))
    col = mezcla(col, oscuro, manchas * suave(n1 + 0.35 * n2 + 0.12 * n3, 0.75, 2.1))
    col *= (1 + 0.045 * est + 0.035 * n4)[..., None]
    # desgrasante: puntos claros y oscuros
    r = np.random.default_rng(seed + 9)
    p = r.random((h // 2, w // 2)).astype(np.float32)
    p = np.asarray(Image.fromarray(p).resize((w, h), Image.BICUBIC))
    col = mezcla(col, claro * 1.15, grano * 0.55 * suave(p, 0.9965, 0.9998))
    col = mezcla(col, oscuro, grano * 0.6 * suave(1 - p, 0.9965, 0.9998))
    # desgaste: zonas donde se perdió el pulimento
    des = suave(n2 * 0.6 + n3 * 0.55 + n1 * 0.3, 0.9, 1.7) * desgaste
    col = mezcla(col, claro * 0.95, des * 0.55)
    ray = rasgunos(h, w, int(260 * desgaste * 2), seed + 5, (30 * e, 240 * e), 1, 0.5)
    col = mezcla(col, claro, ray * 0.35)
    alt = 1.1 * e * n3 * 0.5 + 0.28 * n4 * e + 0.55 * est * estrias * e - ray * 1.2 * e - des * 1.6 * e
    rug = pulido + 0.10 * n3 * 0.5 + 0.28 * des + 0.18 * ray + 0.05 * n4
    return np.clip(col, 0, 1), alt.astype(np.float32), np.clip(rug, 0.16, 1).astype(np.float32)


def guarda_pbr(base, nombre, col, alt, rug, fuerza=1.0, calidad=90):
    guarda(f'{base}/{nombre}-color.jpg', col, calidad)
    guarda(f'{base}/{nombre}-normal.jpg', normales(alt, fuerza), 93)
    guarda(f'{base}/{nombre}-rug.jpg', rug, 88)
