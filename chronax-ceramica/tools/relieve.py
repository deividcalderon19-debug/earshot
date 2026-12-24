"""Relieve de Mesoamérica modelado como si fuera barro, con las tres regiones del guion como máscaras.

Datos: teselas Terrarium (AWS Open Data, zoom 7) y Natural Earth 1:10 000 000 (dominio público).
  assets-src/dem/{x}-{y}.png con x 26-33, y 54-59, y assets-src/ne/estados.geojson
Las regiones se aproximan con límites estatales actuales; no son fronteras prehispánicas.
Salida: public/tex/relieve-{color,normal}.jpg, public/tex/relieve-mascara.png, public/modelos/relieve.bin, src/data/relieve.json
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from shapely.geometry import shape
from shapely.ops import unary_union

from arcilla import guarda, ruido

R = Path(__file__).resolve().parent.parent
Z, XS, YS = 7, range(26, 34), range(54, 60)


def tesela(x, y):
    a = np.asarray(Image.open(R / f'assets-src/dem/{x}-{y}.png').convert('RGB')).astype(np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


h = np.concatenate([np.concatenate([tesela(x, y) for x in XS], 1) for y in YS], 0)
N = 256 * 2 ** Z


def pix(lon, lat):
    s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * N - 256 * XS[0], (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * N - 256 * YS[0]


LON0, LON1, LAT1, LAT0 = -106.2, -87.4, 24.0, 13.9
x0, y0 = map(round, pix(LON0, LAT1))
x1, y1 = map(round, pix(LON1, LAT0))
h = h[y0:y1, x0:x1]
H, W = h.shape
print('relieve', h.shape, h.min(), h.max())
tierra = nd.gaussian_filter((h > 0.5).astype(float), 0.7)
# altura visual: raíz suave que levanta las tierras bajas sin aplanar los volcanes
hv = np.where(h > 0, 0.10 + (np.clip(h, 0, 5600) / 5600) ** 0.72, -0.05 - 0.10 * (np.clip(-h, 0, 4000) / 4000) ** 0.6)
hv = nd.gaussian_filter(hv, 0.8)
ANCHO = 20.0  # unidades de escena
esc = ANCHO / W
ALT = 0.66
E = 2  # sobremuestreo de textura
Hz = nd.zoom(hv, E, order=1)
g = ruido(1024, 1024, 5, 1.2) if False else None
rng = np.random.default_rng(3)
grano = nd.zoom(nd.gaussian_filter(rng.normal(size=(H, W)), 1.1), E, order=1)
grano /= grano.std()
fino = nd.gaussian_filter(rng.normal(size=(H * E, W * E)), 0.7)
fino /= fino.std()
alt = np.where(Hz > 0.02, Hz, 0.02) * ALT + (grano * 0.0022 + fino * 0.0012) * nd.zoom(tierra, E, order=1)
dy, dx = np.gradient(alt, esc / E)
k = 1.5
n = np.stack([-dx * k, dy * k, np.ones_like(dx)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
guarda(R / 'public/tex/relieve-normal.jpg', n * 0.5 + 0.5, 93)
# color: barro que aclara con la altitud, mar de obsidiana
P = [(0, '#5d3a24'), (250, '#7a4a2c'), (900, '#9a6138'), (1700, '#b47a49'), (2500, '#c9966a'), (3400, '#dcb794'), (5000, '#f0e0cc')]
hz = np.clip(nd.zoom(h, E, order=1), 0, None)
rgb = np.stack([np.interp(hz, [p[0] for p in P], [int(p[1][i:i + 2], 16) / 255 for p in P]) for i in (1, 3, 5)], -1)
conc = nd.gaussian_filter(Hz, 6) - Hz
rgb *= np.clip(1 - conc * 5.0, 0.55, 1.25)[..., None] * (1 + 0.035 * grano + 0.02 * fino)[..., None]
t = np.clip(nd.zoom(tierra, E, order=1), 0, 1)[..., None]
prof = np.clip(nd.zoom(np.clip(-h, 0, 3500) / 3500, E, order=1), 0, 1)[..., None]
mar = np.array([0.055, 0.06, 0.068]) * (1.25 - 0.65 * prof)
rgb = mar * (1 - t) + rgb * t
costa = np.exp(-((t - 0.5) / 0.22) ** 2)
rgb = rgb * (1 - 0.5 * costa) + np.array([0.85, 0.66, 0.42]) * 0.5 * costa
guarda(R / 'public/tex/relieve-color.jpg', rgb, 93)

d = json.loads((R / 'assets-src/ne/estados.geojson').read_text())
est = {f['properties']['name']: shape(f['geometry']).buffer(0) for f in d['features'] if f['properties'].get('adm0_a3') == 'MEX' and f['properties']['name']}
REG = {'altiplano': ['Distrito Federal', 'México', 'Tlaxcala', 'Puebla', 'Morelos'], 'golfo': ['Veracruz', 'Tabasco'], 'oaxaca': ['Oaxaca']}
capas, cont = [], np.zeros((H, W))
for r, ns in REG.items():
    u = unary_union([est[e] for e in ns])
    im = Image.new('L', (W * 2, H * 2), 0)
    dr = ImageDraw.Draw(im)
    for q in (u.geoms if u.geom_type == 'MultiPolygon' else [u]):
        dr.polygon([((a - x0) * 2, (b - y0) * 2) for a, b in (pix(*c[:2]) for c in q.exterior.coords)], fill=255)
    m = np.asarray(im.resize((W, H), Image.LANCZOS)) / 255.0
    m = nd.gaussian_filter(m, 1.6)
    capas.append(m * np.clip(tierra * 1.3, 0, 1))
guarda(R / 'public/tex/relieve-mascara.png', np.stack(capas, -1))
paso = 3
g2 = (hv * ALT)[::paso, ::paso].astype(np.float32)
(R / 'public/modelos/relieve.bin').write_bytes(g2.tobytes())


def mundo(lon, lat):
    px, py = pix(lon, lat)
    px, py = px - x0, py - y0
    return [round((px / W - .5) * ANCHO, 4), round(float(hv[int(py), int(px)] * ALT), 4), round((py / H - .5) * ANCHO * H / W, 4)]


S = {'teotihuacan': (-98.84389, 19.6925), 'treszapotes': (-95.43333, 18.46667), 'quauhtochco': (-96.56036, 18.82325)}
C = {r: mundo(*unary_union([est[e] for e in ns]).representative_point().coords[0]) for r, ns in REG.items()}
(R / 'src/data/relieve.json').write_text(json.dumps(dict(nx=g2.shape[1], nz=g2.shape[0], ancho=ANCHO, fondo=ANCHO * H / W, sitios={k: mundo(*v) for k, v in S.items()}, regiones=C), indent=1))
print((R / 'src/data/relieve.json').read_text(), rgb.shape)
