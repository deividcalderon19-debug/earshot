"""Motor de las tomas calculadas en Python: cámara, nubes de puntos con profundidad, brillo, etalonaje y salida a video.

Cada toma es una función cuadro(i, t) → imagen lineal float32 (alto, ancho, 3). `toma()` reparte los cuadros entre procesos
y escribe public/clips/<nombre>.mp4. ESC=0.5 calcula a media resolución para revisar.
"""
import math, multiprocessing as mp, os, pathlib, subprocess, sys, time
import cv2, numpy as np
from numba import njit
cv2.setNumThreads(1)
R = pathlib.Path(__file__).resolve().parent.parent; CLIPS = R / "public/clips"; CLIPS.mkdir(parents=True, exist_ok=True)
ESC = float(os.environ.get("ESC", 1)); W, H, FPS = int(1080 * ESC) // 2 * 2, int(1920 * ESC) // 2 * 2, 30
PALETA = dict(obsidiana="#07090A", jade="#2FA57F", jade_claro="#7FE0BC", azul="#3E9BD6", azul_claro="#A8DDF7", oro="#D9B36A", oro_claro="#F4DDA6", tierra="#8A6A4A", piedra="#B7A78F", hueso="#F3EBDD", rojo="#B4533A")

def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
L = {k: lin(v) for k, v in PALETA.items()}
def lim(x, a=0., b=1.): return min(b, max(a, x))
def suave(x): x = lim(x); return x * x * (3 - 2 * x)
def rampa(t, a, b): return suave((t - a) / (b - a)) if b != a else float(t >= a)
def suave2(x): x = lim(x); return x ** 3 * (x * (6 * x - 15) + 10)
def interp(P, u):
    """Catmull-Rom por puntos clave, u en 0..1"""
    P = [np.asarray(p, float) for p in P]; n = len(P) - 1
    if n == 0: return P[0]
    x = lim(u) * n; i = min(int(x), n - 1); t = x - i; p1, p2 = P[i], P[i + 1]; p0 = P[i - 1] if i else 2 * p1 - p2; p3 = P[i + 2] if i + 2 <= n else 2 * p2 - p1
    return .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)

class Camara:
    """cámara de perspectiva; Z hacia arriba, campo vertical en grados"""
    def __init__(s, ojo, mira, fov=45, giro=0., w=None, h=None):
        s.w, s.h = w or W, h or H; s.ojo = np.asarray(ojo, float); f = np.asarray(mira, float) - s.ojo; f /= np.linalg.norm(f); up = np.array([0, 0, 1.]) if abs(f[2]) < .9995 else np.array([0, 1., 0])
        r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
        if giro: a = math.radians(giro); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
        s.M = np.stack([r, -u, f]); s.f = s.h / 2 / math.tan(math.radians(fov) / 2)
    def __call__(s, p):
        q = (np.asarray(p, float) - s.ojo) @ s.M.T; z = np.maximum(q[..., 2], 1e-6); return s.w / 2 + s.f * q[..., 0] / z, s.h / 2 + s.f * q[..., 1] / z, q[..., 2]

@njit(cache=True, fastmath=True)
def _salpica(img, zb, P, C, M, ojo, f, tam, cerca, rmax, cobertura):
    h, w = zb.shape; cx, cy = w * .5, h * .5
    for i in range(P.shape[0]):
        x, y, z = P[i, 0] - ojo[0], P[i, 1] - ojo[1], P[i, 2] - ojo[2]; d = M[2, 0] * x + M[2, 1] * y + M[2, 2] * z
        if d < cerca: continue
        u = cx + f * (M[0, 0] * x + M[0, 1] * y + M[0, 2] * z) / d; v = cy + f * (M[1, 0] * x + M[1, 1] * y + M[1, 2] * z) / d
        if u < -8 or v < -8 or u >= w + 8 or v >= h + 8: continue
        r = min(rmax, max(cobertura, f * tam / d)); a, b, c, e = int(math.floor(u - r * .5 + .5)), int(math.floor(u + r * .5 + .5)), int(math.floor(v - r * .5 + .5)), int(math.floor(v + r * .5 + .5))
        if b <= a: b = a + 1
        if e <= c: e = c + 1
        for yy in range(max(0, c), min(h, e)):
            for xx in range(max(0, a), min(w, b)):
                if d < zb[yy, xx]:
                    zb[yy, xx] = d; img[yy, xx, 0] = C[i, 0]; img[yy, xx, 1] = C[i, 1]; img[yy, xx, 2] = C[i, 2]

def nube(cam, P, C, tam=.5, cerca=.5, rmax=7., minimo=1., img=None, zb=None):
    if img is None: img = np.zeros((cam.h, cam.w, 3), np.float32)
    if zb is None: zb = np.full((cam.h, cam.w), 1e9, np.float32)
    _salpica(img, zb, P, C, cam.M.astype(np.float32), cam.ojo.astype(np.float32), np.float32(cam.f), np.float32(tam), np.float32(cerca), np.float32(rmax), np.float32(minimo)); return img, zb

@njit(cache=True, fastmath=True)
def _edl(zl, k, r):
    h, w = zl.shape; s = np.ones((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            z = zl[y, x]
            if z > 19: continue
            a = 0.
            for dy, dx in ((-r, 0), (r, 0), (0, -r), (0, r), (-r, -r), (r, r), (-r, r), (r, -r)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < h and 0 <= xx < w: a += max(0., min(.25, z - zl[yy, xx]))
            s[y, x] = math.exp(-k * a / 8)
    return s
@njit(cache=True, fastmath=True)
def _cierra(img, zb, tol, minimo):
    h, w = zb.shape; I = img.copy(); Z = zb.copy()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            z = zb[y, x]; lim = z * (1 - tol); n = 0; r = g = b = s = 0.
            for j in range(-1, 2):
                for i in range(-1, 2):
                    q = zb[y + j, x + i]
                    if q < lim: n += 1; r += img[y + j, x + i, 0]; g += img[y + j, x + i, 1]; b += img[y + j, x + i, 2]; s += q
            if n >= minimo: I[y, x, 0] = r / n; I[y, x, 1] = g / n; I[y, x, 2] = b / n; Z[y, x] = s / n
    return I, Z
def cierra(img, zb, tol=.012, veces=3, minimo=5):
    """tapa los poros de una superficie de puntos: un pixel lejano rodeado de vecinos cercanos toma el valor de ellos"""
    for _ in range(veces): img, zb = _cierra(img, zb, tol, minimo)
    # huecos que siguen abiertos: la apertura morfológica de la profundidad los detecta y se rellenan con el promedio vecino
    r = 2 * max(1, round(6 * ESC)) + 1; k = np.ones((r, r), np.uint8); zo = cv2.dilate(cv2.erode(zb, k), k); h = zb > zo * (1 + 2.5 * tol)
    if h.any():
        v = (~h).astype(np.float32); num, den = cv2.GaussianBlur(img * v[..., None], (0, 0), r / 3.), cv2.GaussianBlur(v, (0, 0), r / 3.)[..., None]; img = np.where(h[..., None], num / np.maximum(den, 1e-3), img).astype(np.float32); zb = np.where(h, zo, zb).astype(np.float32)
    return img, zb
def edl(img, zb, k=60., r=2):
    """sombreado por profundidad, el que usan los visores de nubes de puntos"""
    zl = np.log2(np.minimum(zb, 1e6)).astype(np.float32); e = max(1, round(r * ESC)); return img * (_edl(zl, k, e) * .65 + _edl(zl, k * .7, e * 3) * .35)[..., None]

def brillo(img, fuerza=.35, umbral=.6, radio=22):
    e = max(ESC, .01); b = np.maximum(img - umbral, 0); s = cv2.resize(b, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(s, (0, 0), max(.6, radio * e / 4)) + .5 * cv2.GaussianBlur(s, (0, 0), max(.8, radio * e)); return img + fuerza * cv2.resize(g, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
_v = {}
def vineta(img, k=.35):
    h, w = img.shape[:2]
    if (h, w) not in _v: y, x = np.mgrid[0:h, 0:w].astype(np.float32); _v[(h, w)] = np.clip(((x / w - .5) / .72) ** 2 + ((y / h - .47) / .74) ** 2, 0, 1)
    return img * (1 - k * _v[(h, w)])[..., None]
def curva(x):
    """respuesta fílmica suave (ajuste de Hable normalizado) y codificación sRGB"""
    f = lambda v: ((v * (.22 * v + .03) + .002) / (v * (.22 * v + .3) + .06)) - .0333
    y = np.clip(f(np.maximum(x, 0) * 1.9) / f(np.float32(11.2)) * 1.05, 0, 1); return np.where(y <= .0031308, y * 12.92, 1.055 * np.power(np.maximum(y, 1e-8), 1 / 2.4) - .055)
def a8(img, k=.35, sat=1.0, exp=1.0):
    x = vineta(np.asarray(img, np.float32) * exp, k)
    if sat != 1: g = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]; x = np.maximum(g + (x - g) * sat, 0)
    y = curva(x); y += (np.random.default_rng(7).random(y.shape[:2], np.float32)[..., None] - .5) / 255 * 1.6; return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)

_F = None
def _uno(a):
    i, n = a; im = _F(i, i / FPS); return i, (im if im.dtype == np.uint8 else a8(im)).tobytes()
def toma(nombre, seg, cuadro, procesos=None, crf=12, solo=None):
    """calcula los cuadros en paralelo y los codifica en orden. SOLO=0,40,80 guarda esos cuadros en cache/ver para revisarlos"""
    global _F; _F = cuadro; n = round(seg * FPS); sel = os.environ.get("SOLO"); V = R / "cache/ver"; V.mkdir(parents=True, exist_ok=True)
    if sel:
        idx = [int(float(x) * (n - 1)) if "." in x else int(x) for x in sel.split(",")]; T = []
        for i in idx: t = time.time(); im = cuadro(i, i / FPS); im = im if im.dtype == np.uint8 else a8(im); T.append(im); print(nombre, i, f"{time.time() - t:.2f}s", im.shape, flush=True)
        cv2.imwrite(str(V / f"{nombre}.jpg"), np.hstack(T)[..., ::-1], [1, 90]); return
    f = CLIPS / f"{nombre}.mp4"; tmp = f.with_suffix(".parcial.mp4"); t0 = time.time()
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-g", "12", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(tmp)], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(procesos or int(os.environ.get("PROC", 4))) as p:
        for i, b in p.imap(_uno, [(i, n) for i in range(n)], chunksize=1): ff.stdin.write(b)
    ff.stdin.close(); assert ff.wait() == 0; os.replace(tmp, f); print(f"{nombre}: {n} cuadros en {time.time() - t0:.0f} s", flush=True)
