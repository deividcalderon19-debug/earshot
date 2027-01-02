"""Rótulos, subtítulos y efectos 2D. Cada función dibuja sobre un cuadro BGR en coma flotante (0-1)."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = Path(__file__).resolve().parent.parent; W, H = 1080, 1920
AMBAR, CREMA, BARRO, VERDE, NEGRO = (255, 176, 46), (247, 240, 224), (204, 112, 72), (150, 176, 96), (11, 11, 12)      # el ámbar se reserva para conducir la mirada
FU = R / "assets" / "fuentes"; ARCH = dict(cg="cormorant-garamond-700-normal", cg6="cormorant-garamond-600-normal", ci="cormorant-garamond-600-italic", i5="inter-500-normal", i6="inter-600-normal", i7="inter-700-normal")
@lru_cache(64)
def fuente(f, t): return ImageFont.truetype(str(FU / (ARCH[f] + ".ttf")), t)
def suave(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def sale(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def visible(t, a, b, e=.35, s=.30): return min(suave((t - a) / e), suave((b - t) / s)) if a < t < b else 0.0


def pega(im, capa, x, y, op=1.0):
    """Capa premultiplicada (BGR, alfa) en la esquina x, y; admite posiciones con decimales."""
    if op <= .003: return
    c, a = capa; h, w = a.shape; fx, fy = x - np.floor(x), y - np.floor(y); x, y = int(np.floor(x)), int(np.floor(y))
    if fx > .02 or fy > .02: M = np.float32([[1, 0, fx], [0, 1, fy]]); c = cv2.warpAffine(c, M, (w + 1, h + 1)); a = cv2.warpAffine(a, M, (w + 1, h + 1)); h, w = a.shape
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; d = im[y0:y1, x0:x1]; d *= 1 - a[s][..., None] * op; d += c[s] * op


def _capa(img): p = np.asarray(img, np.float32) / 255; a = p[..., 3]; return p[..., 2::-1] * a[..., None], a.copy()


LNUM = ["lnum"]                                                          # cifras modernas: con las antiguas de Cormorant, 111 parece III
def ancho(txt, f, t, tr=0): F = fuente(f, t); return sum(F.getlength(c, features=LNUM) for c in txt) + tr * (len(txt) - 1) if tr else F.getlength(txt, features=LNUM)


@lru_cache(512)
def texto(txt, f, t, color=CREMA, tr=0.0, sombra=.75, radio=None):
    """Línea de texto con sombra difusa. Devuelve (capa, ancho, alto, margen)."""
    F = fuente(f, t); w = int(ancho(txt, f, t, tr)) + 4; as_, de = F.getmetrics(); h = as_ + de; m = int(max(18, t * .45)); g = Image.new("L", (w + 2 * m, h + 2 * m), 0); d = ImageDraw.Draw(g)
    if tr:
        x = m
        for k, c in enumerate(txt): d.text((x, m), c, font=F, fill=255, features=LNUM); x += F.getlength(c) + tr
    else: d.text((m, m), txt, font=F, fill=255, features=LNUM)
    o = Image.new("RGBA", g.size, (*color, 0)); a = np.asarray(g, np.float32) / 255; r = radio or max(5, t * .16)
    s = np.clip(np.asarray(g.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 * 1.9, 0, 1) * sombra; al = a + s * (1 - a); c = np.zeros((*a.shape, 3), np.float32)
    for i, v in enumerate(color[::-1]): c[..., i] = v / 255 * a
    for i, v in enumerate(NEGRO[::-1]): c[..., i] += v / 255 * s * (1 - a)
    return (c, al), w, h, m


def escribe(im, txt, x, y, f, t, color=CREMA, op=1.0, tr=0.0, al="c", sombra=.75):
    """y es la línea superior de la caja del texto."""
    c, w, h, m = texto(txt, f, t, color, tr, sombra); x = x - w / 2 if al == "c" else x - w if al == "d" else x; pega(im, c, x - m, y - m, op); return w, h


def revela(im, txt, x, y, f, t, u, color=CREMA, tr=0.0, op=1.0, sombra=.7):
    """Título que se descubre letra a letra con un desplazamiento corto. u de 0 a 1."""
    w = ancho(txt, f, t, tr or .01); px = x - w / 2; F = fuente(f, t)
    for k, ch in enumerate(txt):
        v = sale(u * (1 + .09 * len(txt)) - .09 * k) if len(txt) < 14 else sale(u * 1.8 - .8 * k / len(txt)); c, _, _, m = texto(ch, f, t, color, 0, sombra) if ch != " " else (None, 0, 0, 0)
        if c is not None: pega(im, c, px - m, y - m + (1 - v) * t * .16, v * op)
        px += F.getlength(ch) + tr


def linea(im, p, q, color=CREMA, g=2.0, op=1.0, u=1.0):
    if op <= 0 or u <= 0: return
    p, q = np.float32(p), np.float32(q); q = p + (q - p) * u; x0, y0 = np.floor(np.minimum(p, q) - 8).astype(int); x1, y1 = np.ceil(np.maximum(p, q) + 8).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); a = [tuple(int(round((v - o) * 16)) for v, o in zip(z, (x0, y0))) for z in (p, q)]; cv2.line(m, *a, 255, max(1, int(round(g))), cv2.LINE_AA, 4); s = np.clip(cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32) / 255 * 1.3, 0, .6)[..., None] * op; m = m.astype(np.float32)[..., None] / 255 * op
    d = im[y0:y1, x0:x1]; d *= 1 - s; d *= 1 - m; d += m * np.float32(color[::-1]) / 255


def punto(im, x, y, r=7, color=CREMA, op=1.0, aro=0.0):
    if op <= 0 or not (-60 < x < W + 60 and -60 < y < H + 60): return
    R_ = int(max(r, aro)) + 8; k = 4; n = 2 * R_ * k; m = np.zeros((n, n), np.uint8); cv2.circle(m, (n // 2, n // 2), int(r * k), 255, -1, cv2.LINE_AA)
    if aro: cv2.circle(m, (n // 2, n // 2), int(aro * k), 150, int(2.2 * k), cv2.LINE_AA)
    a = cv2.resize(m, (2 * R_, 2 * R_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; pega(im, (a[..., None] * np.float32(color[::-1]) / 255, a), x - R_, y - R_, op)


@lru_cache(64)
def _pastilla(w, h, rad=None):
    k = 4; m = Image.new("L", (w * k, h * k), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * k - 1, h * k - 1], radius=int((rad or h * .28) * k), fill=255); a = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255; return np.float32(NEGRO[::-1]) / 255 * a[..., None], a


def llamada(im, x, y, txt, lado, t, t0, t1, largo=120, dy=-70, tam=36, color=CREMA, codo=None, guia=AMBAR, sub=None):
    """Rótulo sobre pastilla oscura, con punto de anclaje y línea quebrada. lado: -1 izquierda, 1 derecha."""
    o = visible(t, t0, t1, .25, .25)
    if o <= 0 or not np.isfinite([x, y]).all(): return
    u = suave((t - t0) / .45); cx, cy = x + lado * (abs(dy) * .55 if codo is None else codo), y + dy; w = int(max(ancho(txt, "i6", tam), ancho(sub, "i5", int(tam * .68)) if sub else 0)) + 36; h = int(tam * 1.62) + (int(tam * .92) if sub else 0); der = W - (150 if cy > 820 else 56); fx = cx + lado * largo; bx = fx if lado > 0 else fx - w; bx = min(max(bx, 52), der - w); fx = bx if lado > 0 else bx + w
    linea(im, (x, y), (cx, cy), guia, 2.6, o, min(1, u * 2)); linea(im, (cx, cy), (fx, cy), guia, 2.6, o, max(0, u * 2 - 1)) if (fx - cx) * lado > 4 else None
    punto(im, x, y, 7, guia, o, 15 + 7 * (.5 + .5 * np.sin((t - t0) * 5)) if t - t0 > .3 else 0); v = suave((t - t0 - .18) / .3) * o; pega(im, _pastilla(w, h, 16), bx, cy - h / 2, v * .78); escribe(im, txt, bx + 18, cy - h / 2 + tam * .19, "i6", tam, color, v, al="i", sombra=0)
    if sub: escribe(im, sub, bx + 18, cy - h / 2 + tam * 1.42, "i5", int(tam * .68), (224, 214, 194), v, al="i", sombra=0)


def etiqueta(im, x, y, txt, op, tam=36, color=CREMA, fuente_="i6"):
    """Rótulo centrado sobre pastilla, sin guía."""
    if op <= .003: return
    w = int(ancho(txt, fuente_, tam)) + 36; h = int(tam * 1.62); pega(im, _pastilla(w, h, 14), x - w / 2, y - h / 2, op * .78); escribe(im, txt, x, y - h / 2 + tam * .19, fuente_, tam, color, op, sombra=0)


def traza(im, P, color=AMBAR, g=3.0, op=1.0, u=1.0, ver=None, relleno=0.0, cerrada=False):
    """Polilínea en pantalla con halo leve; ver: máscara de puntos visibles; relleno: opacidad del interior."""
    P = np.asarray(P, np.float32); ok = np.isfinite(P).all(1) & (np.abs(P) < 6000).all(1)
    if op <= .003 or ok.sum() < 2: return
    m = np.zeros((H, W), np.uint8); k = max(2, int(round(len(P) * min(max(u, 0), 1)))); ver = ok if ver is None else ver & ok; c8 = np.float32(color[::-1]) / 255
    if relleno > 0 and ok.all(): cv2.fillPoly(m, [np.int32(np.round(P * 16))], 255, cv2.LINE_AA, 4); a = (m.astype(np.float32) / 255 * relleno * op)[..., None]; im *= 1 - a; im += a * c8; m[:] = 0
    Q = np.int32(np.round(np.where(ok[:, None], P, 0) * 16)); idx = list(range(k)) + ([0] if cerrada and u >= 1 else [])
    for i, j in zip(idx, idx[1:]):
        if ver[i] and ver[j]: cv2.line(m, tuple(map(int, Q[i])), tuple(map(int, Q[j])), 255, max(1, int(round(g))), cv2.LINE_AA, 4)
    x0, y0, w, h = cv2.boundingRect(m)
    if w == 0: return
    x0, y0, x1, y1 = max(x0 - 12, 0), max(y0 - 12, 0), min(x0 + w + 12, W), min(y0 + h + 12, H); m = m[y0:y1, x0:x1].astype(np.float32) / 255; s = np.clip(cv2.GaussianBlur(m, (0, 0), 3.5) * 1.2, 0, .55)[..., None] * op; d = im[y0:y1, x0:x1]; d *= 1 - s; m = m[..., None] * op; d *= 1 - m; d += m * c8


def ficha(im, t, t0, t1, titulo, pie):
    """Identificación de la imagen: qué es y de quién es."""
    o = visible(t, t0 + .25, t1 - .1, .35, .25)
    if o <= 0: return
    x = 62 - (1 - sale((t - t0 - .25) / .5)) * 18; y = 232; h = 66 if pie else 36; w = int(max(ancho(titulo, "i6", 29), ancho(pie or "", "i5", 23))); pega(im, _pastilla(w + 52, h + 30, 14), x - 12, y - 15, o * .50); im[y:y + h, int(x):int(x) + 4] = im[y:y + h, int(x):int(x) + 4] * (1 - o) + np.float32(BARRO[::-1]) / 255 * o
    escribe(im, titulo, x + 20, y - 4, "i6", 29, CREMA, o, al="i", sombra=.5)
    if pie: escribe(im, pie, x + 20, y + 34, "i5", 23, (226, 218, 200), o * .95, al="i", sombra=.5)


def subtitulo(im, t, subs, palabras, y=1392):
    """Dos líneas como máximo, cortadas por unidad de sentido en guion/subtitulos.txt. Cada palabra gana brillo cuando Dalia la dice."""
    for s in subs:
        if not s["ini"] - .02 <= t < s["fin"]: continue
        P = palabras[s["pal"][0]:s["pal"][1]]; T = 54; sp = ancho(" ", "i6", T); o = min(suave((t - s["ini"] + .03) / .12), suave((s["fin"] - t) / .09)); k = 0; yy = y if len(s["lineas"]) == 2 else y + 34
        L = [l.split() for l in s["lineas"]]; A = [[ancho(x, "i6", T) for x in l] for l in L]; an = [sum(a) + sp * (len(a) - 1) for a in A]; w = int(max(an)) + 64; h = 70 * len(L) + 34; pega(im, _pastilla(w, h, 20), (W - w) / 2, yy - 15, o * .56)
        for l, a, q in zip(L, A, an):
            x = (W - q) / 2
            for p, z in zip(l, a): v = .70 + .30 * suave((t - P[k]["ini"] + .05) / .12); c, _, _, m = texto(p, "i6", T, CREMA, 0, .9, 8); pega(im, c, x - m, yy - m, o * v); x += z + sp; k += 1
            yy += 70
        return


_v = None
def acabado(im, n):
    """Curva suave, viñeta y grano fino."""
    global _v
    if _v is None: y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = ((x - W / 2) / (W * .78)) ** 2 + ((y - H * .47) / (H * .68)) ** 2; r = np.random.default_rng(3); _v = (1 - .24 * np.clip(d - .12, 0, 1) ** 1.2)[..., None].astype(np.float32), cv2.GaussianBlur(r.normal(size=(H + 200, W + 200)).astype(np.float32), (0, 0), .7) * .019
    im *= _v[0]; l = im @ np.float32([.114, .587, .299]); im += ((1 - l) ** 2)[..., None] * np.float32([.006, .003, -.003]); im += (l ** 2)[..., None] * np.float32([-.010, 0, .008]); r = np.random.default_rng(n); a, b = r.integers(0, 200, 2); im += _v[1][a:a + H, b:b + W, None]; return im


@lru_cache(4)
def _deg(a, b, fuerza): y = np.arange(H, dtype=np.float32); k = np.clip((y - a) / (b - a), 0, 1); k = k * k * (3 - 2 * k); return (1 - fuerza * k)[:, None, None]
def sombra_sub(im, op=1.0): im *= 1 - (1 - _deg(1240, 1700, .50)) * op; im *= 1 - (1 - _deg(330, 120, .30)) * op
