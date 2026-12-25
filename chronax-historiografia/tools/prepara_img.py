"""Recorta y dimensiona las imágenes originales para el montaje.

Uso: python tools/prepara_img.py <carpeta_de_originales>
Solo quita los bordes de la placa o del cartón y reduce el tamaño: no retoca el contenido de ninguna foto.
Las reproducciones del INAH (CC BY-NC-ND) se copian completas, sin recorte ni cambio de tono.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFile, ImageOps
from scipy import ndimage as nd

Image.MAX_IMAGE_PIXELS = None
ImageFile.LOAD_TRUNCATED_IMAGES = True
O = Path(sys.argv[1])
D = Path(__file__).resolve().parent.parent / "public" / "img"
D.mkdir(parents=True, exist_ok=True)

# nombre final: (archivo, recorte en fracciones (x0, y0, x1, y1), lado mayor)
REC = {
    "tren_queretaro": ("tren_queretaro_hd", (.072, .055, .955, .905), 2400),
    "tren_estacion": ("tren_estacion_hd", (.045, .06, .955, .925), 2400),
    "catedral_1880s": ("catedral_1880s_hd", (.045, .075, .955, .915), 2400),
    "mercado": ("mercado_hd", (.045, .09, .955, .87), 2000),
    "correos": ("correos_int_hd", (.05, .085, .955, .885), 2200),
    "catedral_1903": ("catedral_1903_hd", (.088, .12, .490, .86), 1500),
    "orizaba_cardado": ("orizaba_card_hd", (.100, .13, .485, .86), 1500),
    "orizaba_hilado": ("orizaba_hil_hd", (.095, .13, .490, .86), 1500),
    "jalapa_1903": ("jalapa_1903_hd", (.092, .13, .490, .83), 1500),
    "cal_1926": ("cal_1926_hd", (.505, .13, .880, .86), 1500),
    "juarez_1911": ("juarez_1911_hd", (.045, .058, .955, .925), 2200),
    "madero_1911": ("madero_1911_hd", (.035, .06, .925, .93), 2200),
    "zapata_1911": ("zapata_1911_hd", (.075, .08, .865, .935), 2200),
    "villa": ("villa_hd", (.05, .06, .945, .925), 2200),
    "mora": ("mora", (0, 0, 1, .905), 1200),
    "alaman": ("alaman", (0, 0, 1, 1), 1200),
    "sierra": ("sierra_b", (.035, .115, .955, .905), 2000),
    "zavala_1950": ("zavala_unesco", (.012, .015, .985, .985), 2600),
    # de pie, tercero desde la izquierda en la foto de la UNESCO
    "zavala": ("zavala_unesco", (.367, .172, .494, .3735), 1200),
    "disturnell": ("disturnell", (0, 0, 1, 1), 3000),
    "catedral_2024": ("catedral_2024", (0, 0, 1, 1), 1920),
    **{f"m68_{n}": (f"m68_{n}", (0, 0, 1, 1), 1920) for n in "60 54 37 16 48 34 09 44 35 39 61".split()},
    "nebel_plaza": ("nebel_plaza", (0, 0, 1, 1), 2400),
    "alaman_1861": ("alaman_1861", (0, 0, 1, 1), 1400),
    "alaman_ms": ("alaman_ms", (.028, .006, .984, .982), 1800),
    "sinaia": ("sinaia", (0, 0, 1, 1), 1800),
    "sinaia_lista": ("sinaia_lista", (0, 0, 1, 1), 1800),
    "carta_exilio": ("carta_1", (.02, .02, .97, .97), 1700),
    "huichol_1": ("huichol_1", (.0, .0, 1, 1), 1460),
    "huichol_2": ("huichol_2", (0, 0, 1, 1), 1800),
    "mascarones_1893": ("mascarones_1893", (0, 0, 1, 1), 1200),
    "mascarones_1940": ("mascarones_1940", (0, 0, 1, 1), 1200),
    "colmex_edificio": ("colmex_ed", (0, 0, 1, 1), 1280),
    "otero_portada": ("otero_portada", (.012, 0, .985, .992), 1700),
    "sierra_portada": ("sierra_portada", (.045, .0, .955, .97), 1500),
    "sierra_titulo": ("sierra_titulo", (.0, .035, .95, .965), 1371),
    "fuego_1911": ("fuego_1911_hd", (.05, .07, .95, .92), 2200),
    "cdmx_2025": ("cdmx_2024", (.20, 0, .80, 1), 1500),
    # INAH: completas
    "inah_censo": ("censo_1939", (0, 0, 1, 1), 1800),
    "inah_cu_1955": ("cu_1955", (0, 0, 1, 1), 1800),
    "inah_cu_1960": ("cu_1960", (0, 0, 1, 1), 1800),
    "inah_otero": ("otero_inah", (0, 0, 1, 1), 1800),
    "inah_ogorman": ("ogorman_90", (0, 0, 1, 1), 2200),
}


def abre(n):
    for e in (".jpg", ".png", ".tif"):
        p = O / (n + e)
        if p.exists():
            return ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    return None


falta = []
for fin, (org, (a, b, c, d), m) in REC.items():
    im = abre(org)
    if im is None:
        falta.append(org)
        continue
    w, h = im.size
    im = im.crop((round(a * w), round(b * h), round(c * w), round(d * h)))
    im.thumbnail((m, m), Image.LANCZOS)
    im.save(D / f"{fin}.jpg", quality=90, optimize=True)

# hojas volantes: se conserva el papel completo y solo se vuelve transparente el fondo negro del escáner
for fin, (a, b, c, d) in {"hoja_madero": (.502, 0, 1, 1), "hoja_juarez": (0, 0, 1, 1), "hoja_orozco": (0, 0, 1, 1)}.items():
    im = abre(fin)
    if im is None:
        falta.append(fin)
        continue
    w, h = im.size
    im = im.crop((round(a * w), round(b * h), round(c * w), round(d * h)))
    im.thumbnail((1700, 1700), Image.LANCZOS)
    osc = nd.uniform_filter(np.asarray(im.convert("L")).astype(float), 5) < 95
    et, _ = nd.label(np.pad(osc, 1, constant_values=True))
    alfa = nd.gaussian_filter((~nd.binary_dilation(et == et[0, 0], iterations=3)[1:-1, 1:-1]).astype(float), 1)
    im.putalpha(Image.fromarray((alfa * 255).astype("uint8")))
    im.save(D / f"{fin}.webp", quality=88)
    print(fin, im.size)
print("faltan:", falta)
