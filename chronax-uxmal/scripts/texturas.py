"""Genera texturas de piedra, estuco, roca y vegetación que se repiten sin costura (2048 px)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
SAL = Path(__file__).resolve().parent.parent / "modelos" / "texturas"; SAL.mkdir(parents=True, exist_ok=True)
N = 2048
rng = np.random.default_rng(1842)

def ruido(beta, lo=1, hi=900, sem=None, anis=(1, 1)):
    """Ruido fractal periódico (espectro 1/f^beta), normalizado a media 0 y desviación 1."""
    r = np.random.default_rng(sem) if sem is not None else rng
    f = np.fft.fftfreq(N) * N
    k = np.hypot(f[:, None] * anis[0], f[None, :] * anis[1]); k[0, 0] = 1
    esp = np.where((k >= lo) & (k <= hi), k ** (-beta / 2), 0)
    a = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * esp).real
    return ((a - a.mean()) / a.std()).astype(np.float32)

def guarda(nombre, color, alto, _=None):
    Image.fromarray((np.clip(color, 0, 1) * 255).astype(np.uint8)).save(SAL / f"{nombre}_color.jpg", quality=93)
    lo, hi = np.percentile(alto, [.3, 99.7])          # mapa de altura para el relieve del sombreador
    Image.fromarray((np.clip((alto - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)).save(SAL / f"{nombre}_alto.jpg", quality=95)
    print(nombre, color.mean((0, 1)).round(2))

mezcla = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
c = lambda *v: np.array(v, np.float32) / 255

def silleria(nombre, hileras, ancho, junta, tonos, patina, sem):
    """Sillares careados en hileras, como el revestimiento de los muros puuc."""
    r = np.random.default_rng(sem)
    ids = np.zeros((N, N), np.int32); borde = np.zeros((N, N), bool)
    hs = r.uniform(.8, 1.2, hileras); ys = np.r_[0, np.cumsum(hs / hs.sum() * N)].round().astype(int); k = 1
    for i in range(hileras):
        m = max(3, int(round(N / ancho / r.uniform(.85, 1.15)))); w = r.uniform(.6, 1.5, m)
        xs = (np.r_[0, np.cumsum(w / w.sum() * N)] + r.integers(0, N)).round().astype(int)
        for j in range(m):
            cols = np.arange(xs[j], xs[j + 1]) % N; ids[ys[i]:ys[i + 1], cols] = k; k += 1
            borde[ys[i]:ys[i + 1], xs[j] % N] = True
        borde[ys[i], :] = True
    t = np.tile(borde, (3, 3))[N - 64:2 * N + 64, N - 64:2 * N + 64]
    d = distance_transform_edt(~t)[64:-64, 64:-64].astype(np.float32) + ruido(2.2, 8, 400, sem + 1) * 1.6
    bloque = np.clip(d / junta, 0, 1)
    tono = r.integers(0, len(tonos), k); luz = r.normal(1, .07, k); alt = r.normal(0, 1, k)
    tonos = np.array(tonos); tonos = tonos.mean(0) + (tonos - tonos.mean(0)) * .55          # variación contenida entre sillares
    col = tonos[tono][ids] * luz[ids][..., None]
    f1, f2, f3 = ruido(1.8, 2, 900, sem + 2), ruido(1.2, 30, 900, sem + 3), ruido(2.4, 1, 60, sem + 4, (1, 3.5))
    col = col * (1 + .055 * f1 + .05 * f2)[..., None]
    col = mezcla(col, c(96, 92, 84), (f3 - 0.9) * .55 * patina)          # escurrimientos y líquenes
    col = mezcla(c(104, 90, 72) * .62, col, bloque)
    pic = np.clip(ruido(1.0, 120, 900, sem + 5) - 1.7, 0, 2)
    alto = bloque * 6 + alt[ids] * 1.1 * bloque + f1 * .7 + f2 * .5 - pic * 1.6
    guarda(nombre, col, alto, .55)

puuc = [c(206, 184, 150), c(196, 168, 130), c(188, 152, 118), c(212, 196, 168), c(176, 160, 138), c(200, 176, 146)]
silleria("sillar", 14, 200, 9, puuc, .8, 3)                # muro liso: 4 m por lado, sillares de ~0,3 × 0,4 m
silleria("piramide", 26, 125, 8, [c(186, 174, 152), c(170, 158, 138), c(196, 184, 160), c(160, 148, 128), c(182, 164, 136)], 1.0, 11)

# piedra tallada (sin juntas): mosaico de grecas, celosías y mascarones
f1, f2, f3 = ruido(2.0, 1, 900, 21), ruido(1.0, 40, 900, 22), ruido(2.6, 1, 40, 23)
t = mezcla(np.broadcast_to(c(214, 196, 164), (N, N, 3)), c(190, 162, 126), .5 + .32 * f3)
t = t * (1 + .05 * f1 + .05 * f2)[..., None]
pic = np.clip(ruido(1.0, 90, 800, 24) - 1.5, 0, 2)
guarda("talla", t * (1 - .2 * pic)[..., None], f1 * 1.6 + f2 * .9 - pic * 2.4, .5)

# roca caliza del subsuelo (sascab y estratos)
e1, e2, e3, e4 = ruido(2.2, 1, 900, 31), ruido(1.1, 30, 900, 32), ruido(2.6, 1, 120, 33, (1.9, .8)), ruido(2.0, 3, 120, 34)
r = mezcla(np.broadcast_to(c(206, 192, 164), (N, N, 3)), c(160, 136, 104), .42 + .34 * e3)
r = mezcla(r, c(226, 216, 194), (e4 - .7) * .35); oq = np.clip(e4 * .6 + e2 * .5 - 1.35, 0, 1.5)
guarda("roca", r * (1 + .07 * e1 + .06 * e2)[..., None] * (1 - .42 * np.clip(oq, 0, 1))[..., None], e1 * 5 + e3 * 2.4 + e2 * 1.5 - oq * 8, .5)

# caliza en corte: estratos horizontales, fisuras y oquedades
b1, b2, b3, b4 = ruido(2.4, 1, 300, 35, (1, 4.5)), ruido(1.3, 20, 900, 36, (1, 2.2)), ruido(2.6, 1, 30, 37), ruido(1.5, 6, 260, 38)
yy = (np.arange(N)[:, None] + 26 * ruido(3.0, 1, 12, 39)) % N; rb = np.random.default_rng(40); cor = np.sort(rb.choice(N, 15, replace=False)); tb = np.r_[rb.normal(0, 1, 15)]; kb = np.searchsorted(cor, yy) % 15
dj = np.min(np.abs(yy[..., None] - cor[None, None, :]), -1); junta = np.clip(1 - dj / 3.2, 0, 1) * np.clip(.5 + .8 * b3, 0, 1); fis = np.clip(1 - np.abs(b4) / .035, 0, 1) * np.clip(b3 - .5, 0, 1); oq = np.clip(ruido(1.2, 26, 300, 44) - 2.0, 0, 1)
q = mezcla(np.broadcast_to(c(210, 194, 164), (N, N, 3)), c(178, 154, 120), .40 + .16 * tb[kb] + .13 * b1 + .10 * b3) * (1 + .045 * b2)[..., None]; q = q * (1 - .38 * junta - .30 * fis - .42 * oq)[..., None]
guarda("estrato", q, b1 * 1.2 + b2 * 1.2 + tb[kb] * 1.1 - junta * 6 - fis * 4 - oq * 6, .5)

# estuco
s1, s2, s3 = ruido(2.6, 1, 300, 41), ruido(1.4, 20, 900, 42), ruido(2.8, 1, 20, 43)
s = mezcla(np.broadcast_to(c(228, 217, 194), (N, N, 3)), c(206, 186, 152), .4 + .3 * s3) * (1 + .028 * s1 + .02 * s2)[..., None]
guarda("estuco", s, s1 * 1.4 + s2 * .35, .35)

# suelo con hierba y dosel de selva baja
g1, g2, g3 = ruido(2.0, 2, 200, 51), ruido(.6, 100, 1000, 52), ruido(2.6, 1, 24, 53)
g = mezcla(np.broadcast_to(c(92, 104, 52), (N, N, 3)), c(140, 128, 78), .38 + .34 * g3 + .16 * g1) * (1 + .15 * g2)[..., None]
guarda("hierba", g, g1 * 2 + g2 * 2.4, .6)
h1, h2, h3 = ruido(.9, 14, 260, 61), ruido(.3, 120, 1000, 62), ruido(2.4, 1, 20, 63)
h = mezcla(np.broadcast_to(c(50, 72, 34), (N, N, 3)), c(104, 124, 58), .4 + .28 * h1 + .2 * h3) * (1 + .2 * h2)[..., None]
guarda("hoja", h, h1 * 4.5 + h2 * 3, .7)
# tierra rojiza (terra rossa, kankab)
k1, k2 = ruido(2.0, 2, 500, 71), ruido(.8, 80, 1000, 72)
k = mezcla(np.broadcast_to(c(128, 78, 50), (N, N, 3)), c(166, 120, 84), .42 + .3 * k1) * (1 + .1 * k2)[..., None]
guarda("tierra", k, k1 * 3 + k2 * 2, .6)

# techo de palma (huano): fibras verticales en hiladas
p1, p2 = ruido(1.2, 6, 1000, 75, (.12, 1)), ruido(2.2, 1, 60, 76); fila = (np.arange(N) % (N // 8)) / (N // 8); fila = np.broadcast_to(fila[:, None], (N, N))
p = mezcla(np.broadcast_to(c(150, 126, 88), (N, N, 3)), c(104, 88, 66), .42 + .26 * p1 + .2 * p2) * (.72 + .4 * (1 - fila))[..., None]
guarda("palma", p, p1 * 3 - fila * 9, .6)

# cielo equirectangular con cúmulos proyectados sobre un plano de nubes
H, W = 1024, 2048
v, u = np.mgrid[0:H, 0:W].astype(np.float32); el = (.5 - (v + .5) / H) * np.pi; az = (u + .5) / W * 2 * np.pi
ca, cb = ruido(2.3, 2, 900, 81), ruido(2.0, 3, 900, 82)
z = np.clip(np.sin(el), .02, 1); px, py = np.cos(el) * np.cos(az) / z, np.cos(el) * np.sin(az) / z
def muestra(t, esc): return map_coordinates(t, [(py * esc) % N, (px * esc) % N], order=1, mode="grid-wrap")
lejos = np.clip((el - .07) / .30, 0, 1)
n = muestra(gaussian_filter(ca, 2, mode="wrap"), 95) * .8 + muestra(cb, 330) * .2 * lejos
nub = np.clip((n - .32) / .85, 0, 1) ** .8 * lejos
t = np.clip(el / (np.pi / 2), 0, 1) ** .55
cielo = mezcla(np.broadcast_to(c(222, 228, 226), (H, W, 3)), c(58, 116, 182), t)
som = np.clip(1.06 - .26 * np.clip(n - .9, 0, 2), .70, 1.06)
cielo = mezcla(cielo, np.array([.98, .965, .94], np.float32) * som[..., None], nub * .92)
cielo = np.where(el[..., None] < .012, c(222, 228, 226), cielo)
cielo = np.stack([gaussian_filter(cielo[..., i], (.8, .8), mode=("nearest", "wrap")) for i in range(3)], -1)
Image.fromarray((np.clip(cielo, 0, 1) * 255).astype(np.uint8)).save(SAL / "cielo.jpg", quality=94)
