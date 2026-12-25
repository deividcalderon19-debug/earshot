"""Relieves para los dos mapas 3D del reel.

1) Mapa de J. Disturnell (1847): el relieve actual se ajusta a la hoja con puntos de control en la costa (spline de placa delgada).
2) Atlántico: mapa dibujado para el reel, con relieve y costas de las mismas teselas.

Datos: Terrain Tiles en formato Terrarium (AWS Open Data; en México proceden de INEGI, Continental relief, 2016; océanos, ETOPO1).
Uso: python tools/mapas.py <carpeta_de_teselas>   (archivos {z}_{x}_{y}.png)
Salida: public/mapas/{mexico1847,atlantico}.bin, public/mapas/atlantico.jpg y src/data/mapas.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator

R = Path(__file__).resolve().parent.parent
T = Path(sys.argv[1])
D = R / "public" / "mapas"
D.mkdir(parents=True, exist_ok=True)
out = {}


def mosaico(z, xs, ys):
    f = lambda x, y: (lambda a: a[..., 0] * 256.0 + a[..., 1] + a[..., 2] / 256 - 32768)(np.asarray(Image.open(T / f"{z}_{x}_{y}.png").convert("RGB")).astype(np.float64))
    h = np.concatenate([np.concatenate([f(x, y) for x in xs], 1) for y in ys], 0)
    N = 256 * 2 ** z

    def pix(lon, lat):
        s = np.sin(np.radians(lat))
        return (np.asarray(lon) + 180) / 360 * N - 256 * xs[0], (0.5 - np.log((1 + s) / (1 - s)) / (4 * math.pi)) * N - 256 * ys[0]

    return h, pix


# ---------------------------------------------------------------- 1. Disturnell
h, pix = mosaico(5, range(4, 10), range(11, 15))
A, B = 1950, 1385  # retícula en que se midieron los puntos de control
CP = [  # x, y en la hoja; longitud, latitud
    (196, 196, -122.45, 37.8), (222, 352, -120.5, 34.5), (275, 462, -117.2, 32.7), (330, 650, -115.2, 28.1), (555, 935, -109.9, 22.9), (412, 488, -114.8, 31.8),
    (650, 930, -106.4, 23.2), (712, 1062, -105.7, 20.4), (880, 1205, -99.9, 16.85), (1110, 1264, -95.2, 16.2), (1048, 1092, -96.1, 19.2),
    (1005, 962, -97.8, 22.25), (1042, 830, -97.15, 25.95), (1497, 985, -87.1, 21.6), (1337, 1062, -90.5, 19.85), (1130, 688, -94.8, 29.35),
    (1352, 655, -89.2, 29.1), (1682, 800, -81.0, 25.15), (1430, 1255, -88.6, 15.75), (125, 80, -124.3, 40.4), (1700, 400, -76.0, 36.2),
]
cp = np.array(CP, float)
nx, nz = 420, 298
gx, gy = np.meshgrid(np.linspace(0, A, nx), np.linspace(0, B, nz))
ll = RBFInterpolator(cp[:, :2] / 1000, cp[:, 2:], smoothing=0.002, kernel="thin_plate_spline")(np.stack([gx.ravel(), gy.ravel()], 1) / 1000)
px, py = pix(np.clip(ll[:, 0], -134, -68), np.clip(ll[:, 1], 5, 47))
e = nd.map_coordinates(h, [np.clip(py, 0, h.shape[0] - 1), np.clip(px, 0, h.shape[1] - 1)], order=1).reshape(nz, nx)
# solo se levanta el dibujo: fuera del marco y sobre los recuadros la hoja queda plana
m = np.zeros((nz, nx))
q = lambda x, y: (int(x / A * nx), int(y / B * nz))
a, b = q(95, 55), q(1850, 1300)
m[a[1]:b[1], a[0]:b[0]] = 1
for r in ((85, 700, 445, 1310), (445, 905, 480, 1310), (480, 1080, 660, 1310), (660, 1140, 780, 1310), (780, 1215, 880, 1310), (1360, 60, 1860, 395)):
    a, b = q(*r[:2]), q(*r[2:])
    m[a[1]:b[1], a[0]:b[0]] = 0
m = nd.gaussian_filter(m, 3)
e = np.where(e > 0, (np.clip(e, 0, 5000) / 5000) ** 0.8, 0) * m
e = nd.gaussian_filter(e, 0.9)
(D / "mexico1847.bin").write_bytes(e.astype(np.float32).tobytes())
out["mexico1847"] = dict(nx=nx, nz=nz, prop=A / B)
print("Disturnell", e.max())

# ---------------------------------------------------------------- 2. Atlántico
h, pix = mosaico(4, range(2, 10), range(4, 9))
LON0, LON1, LAT1, LAT0 = -119.0, 14.0, 56.0, 4.0
(x0, y0), (x1, y1) = pix(LON0, LAT1), pix(LON1, LAT0)
W, H = 2600, round(2600 * (y1 - y0) / (x1 - x0))
gx, gy = np.meshgrid(np.linspace(x0, x1, W), np.linspace(y0, y1, H))
z = nd.map_coordinates(h, [gy, gx], order=1)
z = nd.gaussian_filter(z, 1.2)
tierra = nd.gaussian_filter((z > 0.5).astype(float), 1.0)
rng = np.random.default_rng(4)
fib = nd.gaussian_filter(rng.normal(size=(H, W)), (0.7, 1.4)); fib /= fib.std()
nub = nd.zoom(nd.gaussian_filter(rng.normal(size=(H // 8 + 1, W // 8 + 1)), 9), 8, order=1)[:H, :W]; nub /= nub.std()
mar = np.array([0.800, 0.690, 0.505])
tie = np.array([0.925, 0.850, 0.685])
rgb = mar * (1 - tierra[..., None]) + tie * tierra[..., None]
# aguada a lo largo de la costa, como en los mapas grabados
d = nd.distance_transform_edt(tierra < 0.5)
rgb *= (1 - 0.42 * np.exp(-d / 13) * (tierra < 0.5) - 0.16 * np.exp(-d / 60) * (tierra < 0.5))[..., None]
dy, dx = np.gradient(nd.gaussian_filter(np.clip(z, 0, None), 1.3))
som = np.clip(1 + (dx * 0.8 + dy * 0.6) * -0.0035, 0.62, 1.16)
rgb *= (1 + (som - 1) * tierra)[..., None]
rgb *= (1 + fib * 0.013 + nub * 0.028)[..., None]
costa = np.exp(-((tierra - 0.5) / 0.20) ** 2)[..., None]
rgb = rgb * (1 - 0.8 * costa) + np.array([0.20, 0.12, 0.07]) * 0.8 * costa
im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8"))
g = ImageDraw.Draw(im, "RGBA")
P = lambda lon, lat: (float((pix(lon, lat)[0] - x0) / (x1 - x0) * W), float((pix(lon, lat)[1] - y0) / (y1 - y0) * H))
for lo in range(-110, 20, 10):
    g.line([P(lo, la) for la in (LAT1, LAT0)], fill=(70, 42, 24, 70), width=2)
for la in range(10, 60, 10):
    g.line([P(LON0, la), P(LON1, la)], fill=(70, 42, 24, 70), width=2)
F = lambda n, t: ImageFont.truetype(str(R / "blender" / "fuentes" / n), t)


def rot(txt, pos, tam, ang=0, esp=0, col=(60, 34, 20, 215), f="CormorantGaramond-SemiBoldItalic.ttf"):
    ft = F(f, tam)
    w = sum(ft.getlength(c) + esp for c in txt)
    t = Image.new("RGBA", (int(w) + 60, tam * 2), (0, 0, 0, 0))
    q, x = ImageDraw.Draw(t), 30
    for c in txt:
        q.text((x, tam), c, font=ft, fill=col, anchor="lm"); x += ft.getlength(c) + esp
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    x, y = P(*pos)
    im.paste(t, (int(x - t.width / 2), int(y - t.height / 2)), t)


rot("OCÉANO ATLÁNTICO", (-42, 32), 78, 0, 22)
rot("Golfo de México", (-90.5, 25.4), 34, 0, 1)
rot("MÉXICO", (-102.5, 24.2), 50, -36, 6, f="CormorantGaramond-Bold.ttf")
rot("ESPAÑA", (-3.8, 40.0), 50, 0, 6, f="CormorantGaramond-Bold.ttf")
rot("ÁFRICA", (-1, 22), 56, 0, 14)
im.save(D / "atlantico.jpg", quality=90)
nx, nz = 420, round(420 * H / W)
e = nd.zoom(np.where(z > 0, 0.10 + (np.clip(z, 0, 5000) / 5000) ** 0.8, 0), (nz / H, nx / W), order=1)
e = nd.gaussian_filter(e, 0.7)
(D / "atlantico.bin").write_bytes(e.astype(np.float32).tobytes())
L = {"madrid": (-3.70, 40.42), "sete": (3.70, 43.40), "gibraltar": (-6.2, 35.9), "madeira": (-17.2, 32.3), "medio": (-42, 25.8), "sanjuan": (-66.1, 19.4), "yucatan": (-85.9, 22.3), "veracruz": (-95.9, 19.25), "mexico": (-99.13, 19.43)}
u = {k: [round(P(*v)[0] / W, 4), round(P(*v)[1] / H, 4)] for k, v in L.items()}
out["atlantico"] = dict(nx=e.shape[1], nz=e.shape[0], prop=W / H, lugares=u)
(R / "src" / "data" / "mapas.json").write_text(json.dumps(out, indent=1))
print("Atlántico", im.size, e.shape, u)
# comprobación del ajuste: sombreado sobre la hoja
if len(sys.argv) > 2:
    q = np.asarray(Image.open(R / "public/img/disturnell.jpg").convert("RGB").resize((1400, 994))).astype(float)
    ee = nd.zoom(np.frombuffer((D / "mexico1847.bin").read_bytes(), np.float32).reshape(298, 420), (994 / 298, 1400 / 420), order=1)
    q[..., 0] = q[..., 0] * (1 - ee) + 255 * ee; q[..., 1] *= 1 - ee * .9; q[..., 2] *= 1 - ee * .9
    v = Image.fromarray(q.astype("uint8")); w = im.resize((1400, round(1400 * H / W)))
    s = Image.new("RGB", (1400, v.height + w.height)); s.paste(v, (0, 0)); s.paste(w, (0, v.height)); s.save(sys.argv[2], quality=85)
