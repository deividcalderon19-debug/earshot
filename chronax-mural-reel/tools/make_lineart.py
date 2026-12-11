"""Deriva un dibujo de contornos de una pintura real (sin inventar trazos): bordes de las zonas que se separan del fondo.

Uso: python3 tools/make_lineart.py ENTRADA.jpg SALIDA.png [color_hex]
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, dst = sys.argv[1], sys.argv[2]
color = sys.argv[3] if len(sys.argv) > 3 else "#5B1A12"
im = Image.open(src).convert("RGB")
im.thumbnail((1600, 1600))
im = im.filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(1.2))  # quita el moteado del estuco
a = np.asarray(im, np.float32) / 255
# distancia de color respecto al fondo dominante (mediana de los bordes de la imagen)
edge = np.concatenate([a[:20].reshape(-1, 3), a[-20:].reshape(-1, 3), a[:, :20].reshape(-1, 3), a[:, -20:].reshape(-1, 3)])
bg = np.median(edge, 0)
d = np.sqrt(((a - bg) ** 2).sum(-1))
d = np.asarray(Image.fromarray((np.clip(d / 0.5, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
gy, gx = np.gradient(d)
mag = np.hypot(gx, gy)
mag = mag / np.percentile(mag, 99.3)
lines = np.clip((mag - 0.26) * 2.0, 0, 1)
mh, mw = int(lines.shape[0] * 0.03), int(lines.shape[1] * 0.03)
lines[:mh] = lines[-mh:] = 0
lines[:, :mw] = lines[:, -mw:] = 0
# descarta manchas sueltas: solo quedan trazos conectados de cierta longitud
lab, n = ndimage.label(lines > 0.15)
sizes = ndimage.sum(np.ones_like(lines), lab, index=np.arange(1, n + 1))
keep = np.isin(lab, np.nonzero(sizes >= 170)[0] + 1)
lines = lines * keep
lines = np.asarray(Image.fromarray((lines * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255
r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
out = np.zeros((*lines.shape, 4), np.uint8)
out[..., 0], out[..., 1], out[..., 2] = r, g, b
out[..., 3] = (np.clip(lines * 1.15, 0, 1) * 255).astype(np.uint8)
Image.fromarray(out, "RGBA").save(dst, optimize=True)
print(dst, out.shape)
