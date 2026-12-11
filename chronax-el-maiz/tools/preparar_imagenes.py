"""Prepara las imágenes del reel a partir de los originales en assets-src/.

- recorte de silueta (rembg) para objetos fotografiados con fondo de estudio
- encuadre y viraje bicromático (obsidiana → café tierra → crema) para fotografías históricas
Uso: python tools/preparar_imagenes.py [nombre ...]
"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets-src"
OUT = ROOT / "public" / "img"
OUT.mkdir(parents=True, exist_ok=True)

def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def duotone(im, stops=("#141210", "#59412E", "#C9B48E", "#EFE6D2"), contrast=1.08):
    g = np.asarray(ImageOps.grayscale(im), np.float32) / 255
    g = np.clip((g - 0.5) * contrast + 0.5, 0, 1)
    cols = [hexrgb(s) for s in stops]
    pos = np.linspace(0, 1, len(cols))
    out = np.zeros(g.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(g, pos, [col[c] for col in cols])
    return Image.fromarray(out.astype(np.uint8))

def cutout(im, model="isnet-general-use"):
    from rembg import remove, new_session
    im = im.convert("RGB")
    im.thumbnail((2400, 2400), Image.LANCZOS)
    out = remove(im, session=new_session(model), post_process_mask=True)
    a = out.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    out.putalpha(a)
    return out.crop(a.point(lambda v: 255 if v > 12 else 0).getbbox())

JOBS = {
    # The Met (CC0)
    "chicomecoatl-met-307644": ("met/307644-0.jpg", "cut", None, 1500),
    "chicomecoatl-met-307641": ("met/307641-0.jpg", "cut", None, 1400),
    "chicomecoatl-met-307633": ("met/307633-0.jpg", "cut", None, 1400),
    "silbato-dios-maiz-met-312915": ("met/312915-3.jpg", "cut", None, 1600),
    "ornamento-dios-maiz-met-317760": ("met/317760-1.jpg", "cut", None, 1200),
    "vasija-mitologica-met-662967": ("met/662967-0.jpg", "cut", None, 1400),
    "maqueta-casa-nayarit-met-312581": ("met/312581-0.jpg", "cut", None, 1300),
    "deidad-agricola-coa-met-310473": ("met/310473-0.jpg", "cut", None, 1400),
    # Library of Congress (sin restricciones conocidas)
    "tortillas-aguascalientes-loc": ("loc/4a27118v.jpg", "duo", (75, 70, 905, 610), None),
    "desgranando-maiz-guadalajara-loc": ("loc/3c18960v.jpg", "duo", (58, 42, 735, 785), None),
    "teotihuacan-piramide-sol-loc": ("loc/1s33102v.jpg", "duo", (92, 84, 478, 452), None),
    "teotihuacan-valle-loc": ("loc/1s33092v.jpg", "duo", (92, 84, 478, 452), None),
    "mercado-tortillas-guadalupe-loc": ("loc/1s32722v.jpg", "duo", (92, 84, 478, 452), None),
}

only = set(sys.argv[1:])
for name, (src, mode, box, mx) in JOBS.items():
    if only and name not in only:
        continue
    p = SRC / src
    if not p.exists():
        print("falta", src); continue
    im = Image.open(p)
    if box:
        im = im.crop(box)
    if mode == "cut":
        out = cutout(im)
        out.thumbnail((mx, mx), Image.LANCZOS)
        out.save(OUT / f"{name}.png", optimize=True)
        print(name, out.size)
    elif mode == "duo":
        im = duotone(im.convert("RGB"))
        if im.width < 1100:  # amplía con suavidad para no mostrar píxeles
            k = 1100 / im.width
            im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
        im.save(OUT / f"{name}.jpg", quality=90)
        print(name, im.size)

# Fotografía de John Doebley (CC BY 3.0): se separan teocintle, híbrido y maíz con una llave de color sobre el fondo rojo.
def doebley():
    p = SRC / "commons" / "Maize-teosinte.jpg"
    if not p.exists():
        print("falta Maize-teosinte.jpg"); return
    im = Image.open(p).convert("RGB")
    a = np.asarray(im, np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = (r > 120) & (r > g * 1.9) & (r > b * 1.9)
    alpha = np.where(red, 0, 255).astype(np.uint8)
    m = Image.fromarray(alpha).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.1))
    # elimina el reflejo rojo en los bordes
    a2 = a.copy()
    spill = np.clip(r - np.maximum(g, b) - 40, 0, 255)
    a2[..., 0] = r - spill * 0.8
    rgba = Image.fromarray(np.clip(a2, 0, 255).astype(np.uint8)).convert("RGBA")
    rgba.putalpha(m)
    for name, box in [("teocintle", (40, 30, 480, 110)), ("hibrido", (40, 150, 680, 290)), ("maiz", (10, 310, 950, 570))]:
        c = rgba.crop(box)
        bb = c.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        c = c.crop(bb).rotate(90, expand=True, resample=Image.BICUBIC)
        c.save(OUT / f"doebley-{name}.png", optimize=True)
        print("doebley", name, c.size)

if not only or "doebley" in only:
    doebley()
