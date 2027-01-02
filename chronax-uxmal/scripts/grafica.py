"""Rótulos, subtítulos y efectos 2D. Cada función dibuja sobre un cuadro BGR en coma flotante (0-1)."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = Path(__file__).resolve().parent.parent; W, H = 1080, 1920
ORO, HUESO, TURQ, TERRA, NEGRO = (222, 184, 104), (246, 240, 226), (96, 205, 200), (206, 122, 84), (10, 12, 14)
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


def ancho(txt, f, t, tr=0): F = fuente(f, t); return sum(F.getlength(c) for c in txt) + tr * (len(txt) - 1) if tr else F.getlength(txt)


@lru_cache(512)
def texto(txt, f, t, color=HUESO, tr=0.0, sombra=.75, radio=None):
    """Línea de texto con sombra difusa. Devuelve (capa, ancho, alto, margen)."""
    F = fuente(f, t); w = int(ancho(txt, f, t, tr)) + 4; as_, de = F.getmetrics(); h = as_ + de; m = int(max(18, t * .45)); g = Image.new("L", (w + 2 * m, h + 2 * m), 0); d = ImageDraw.Draw(g)
    if tr:
        x = m
        for k, c in enumerate(txt): d.text((x, m), c, font=F, fill=255); x += F.getlength(c) + tr
    else: d.text((m, m), txt, font=F, fill=255)
    o = Image.new("RGBA", g.size, (*color, 0)); a = np.asarray(g, np.float32) / 255; r = radio or max(5, t * .16)
    s = np.clip(np.asarray(g.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 * 1.9, 0, 1) * sombra; al = a + s * (1 - a); c = np.zeros((*a.shape, 3), np.float32)
    for i, v in enumerate(color[::-1]): c[..., i] = v / 255 * a
    for i, v in enumerate(NEGRO[::-1]): c[..., i] += v / 255 * s * (1 - a)
    return (c, al), w, h, m


def escribe(im, txt, x, y, f, t, color=HUESO, op=1.0, tr=0.0, al="c", sombra=.75):
    """y es la línea superior de la caja del texto."""
    c, w, h, m = texto(txt, f, t, color, tr, sombra); x = x - w / 2 if al == "c" else x - w if al == "d" else x; pega(im, c, x - m, y - m, op); return w, h


def revela(im, txt, x, y, f, t, u, color=HUESO, tr=0.0, op=1.0, sombra=.7):
    """Título que se descubre letra a letra con un desplazamiento corto. u de 0 a 1."""
    w = ancho(txt, f, t, tr or .01); px = x - w / 2; F = fuente(f, t)
    for k, ch in enumerate(txt):
        v = sale(u * (1 + .09 * len(txt)) - .09 * k) if len(txt) < 14 else sale(u * 1.8 - .8 * k / len(txt)); c, _, _, m = texto(ch, f, t, color, 0, sombra) if ch != " " else (None, 0, 0, 0)
        if c is not None: pega(im, c, px - m, y - m + (1 - v) * t * .16, v * op)
        px += F.getlength(ch) + tr


def linea(im, p, q, color=ORO, g=2.0, op=1.0, u=1.0):
    if op <= 0 or u <= 0: return
    p, q = np.float32(p), np.float32(q); q = p + (q - p) * u; x0, y0 = np.floor(np.minimum(p, q) - 8).astype(int); x1, y1 = np.ceil(np.maximum(p, q) + 8).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); a = [tuple(int(round((v - o) * 16)) for v, o in zip(z, (x0, y0))) for z in (p, q)]; cv2.line(m, *a, 255, max(1, int(round(g))), cv2.LINE_AA, 4); s = np.clip(cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32) / 255 * 1.3, 0, .6)[..., None] * op; m = m.astype(np.float32)[..., None] / 255 * op
    d = im[y0:y1, x0:x1]; d *= 1 - s; d *= 1 - m; d += m * np.float32(color[::-1]) / 255


def punto(im, x, y, r=7, color=ORO, op=1.0, aro=0.0):
    if op <= 0 or not (-60 < x < W + 60 and -60 < y < H + 60): return
    R_ = int(max(r, aro)) + 8; k = 4; n = 2 * R_ * k; m = np.zeros((n, n), np.uint8); cv2.circle(m, (n // 2, n // 2), int(r * k), 255, -1, cv2.LINE_AA)
    if aro: cv2.circle(m, (n // 2, n // 2), int(aro * k), 150, int(2.2 * k), cv2.LINE_AA)
    a = cv2.resize(m, (2 * R_, 2 * R_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; pega(im, (a[..., None] * np.float32(color[::-1]) / 255, a), x - R_, y - R_, op)


@lru_cache(64)
def _pastilla(w, h):
    k = 4; m = Image.new("L", (w * k, h * k), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * k - 1, h * k - 1], radius=int(h * k * .28), fill=255); a = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255; return np.float32(NEGRO[::-1]) / 255 * a[..., None], a


def llamada(im, x, y, txt, lado, t, t0, t1, largo=120, dy=-70, tam=38, color=HUESO, codo=None):
    """Rótulo sobre pastilla oscura, con punto de anclaje y línea quebrada. lado: -1 izquierda, 1 derecha."""
    o = visible(t, t0, t1, .25, .25)
    if o <= 0: return
    u = suave((t - t0) / .45); cx, cy = x + lado * (abs(dy) * .55 if codo is None else codo), y + dy; w = int(ancho(txt, "i6", tam)) + 36; h = int(tam * 1.62); fx = cx + lado * largo; bx = fx if lado > 0 else fx - w; bx = min(max(bx, 48), W - 48 - w); fx = bx if lado > 0 else bx + w
    linea(im, (x, y), (cx, cy), ORO, 2.6, o, min(1, u * 2)); linea(im, (cx, cy), (fx, cy), ORO, 2.6, o, max(0, u * 2 - 1)) if (fx - cx) * lado > 4 else None
    punto(im, x, y, 7, ORO, o, 15 + 7 * (.5 + .5 * np.sin((t - t0) * 5)) if t - t0 > .3 else 0); v = suave((t - t0 - .18) / .3) * o; pega(im, _pastilla(w, h), bx, cy - h / 2, v * .74); escribe(im, txt, bx + 18, cy - tam * .62, "i6", tam, color, v, al="i", sombra=0)


@lru_cache(64)
def _velo(w):
    a = np.zeros((190, w + 120), np.float32); a[52:138, 44:w + 62] = 1; return cv2.GaussianBlur(a, (0, 0), 20)


def ficha(im, t, t0, t1, titulo, pie):
    """Identificación de la imagen: qué es y de quién es."""
    o = visible(t, t0 + .25, t1 - .1, .35, .25)
    if o <= 0: return
    x = 62 - (1 - sale((t - t0 - .25) / .5)) * 18; y = 232; h = 64 if pie else 34; v = _velo(int(max(ancho(titulo, "i6", 27), ancho(pie or "", "i5", 21)))); q = im[y - 62:y - 62 + v.shape[0], :min(v.shape[1], W)]; q *= 1 - v[:, :q.shape[1], None] * .46 * o; im[y:y + h, int(x):int(x) + 4] = im[y:y + h, int(x):int(x) + 4] * (1 - o) + np.float32(ORO[::-1]) / 255 * o
    escribe(im, titulo, x + 20, y - 4, "i6", 27, HUESO, o, al="i", sombra=.85)
    if pie: escribe(im, pie, x + 20, y + 34, "i5", 21, (226, 218, 200), o * .95, al="i", sombra=.85)


CLAVE = {"uxmal", "puuc", "chaac", "chultún", "lluvia", "agua", "aguadas", "estuco", "litros", "cisterna", "grecas", "celosías", "mascarones", "adivino", "yucatán", "ovalada", "liso"}


def subtitulo(im, t, subs, palabras, y=1452):
    for s in subs:
        if not s["ini"] - .02 <= t < s["fin"]: continue
        P = [p for p in palabras if s["ini"] - .01 <= p["ini"] < s["fin"]]; tx = [p["p"] for p in P]; T = 51; sp = ancho(" ", "i6", T); an = [ancho(x, "i6", T) for x in tx]; tot = sum(an) + sp * (len(an) - 1); cortes = [len(tx)]
        if tot > 860: k = min(range(1, len(tx)), key=lambda i: abs(sum(an[:i]) + sp * (i - 1) - sum(an[i:]) - sp * (len(tx) - i - 1)) + (90 if tx[i - 1].lower() in ("la", "las", "los", "el", "de", "una", "un", "en", "y", "al") else 0)); cortes = [k, len(tx)]
        o = min(suave((t - s["ini"] + .02) / .14), suave((s["fin"] - t) / .10)); yy = y if len(cortes) == 2 else y + 32; a = 0
        for b in cortes:
            x = (W - sum(an[a:b]) - sp * (b - a - 1)) / 2
            for i in range(a, b):
                w = tx[i].strip("¿?.,:").lower(); v = .74 + .26 * suave((t - P[i]["ini"] + .05) / .12); c, _, _, m = texto(tx[i], "i6", T, ORO if w in CLAVE else HUESO, 0, .95, 9); pega(im, c, x - m, yy - m, o * v); x += an[i] + sp
            a = b; yy += 66
        return


@lru_cache(1)
def _estratos():
    L = []
    for k, (n, l, g, br, des) in enumerate(((520, 46, 1, .20, .9), (300, 92, 2, .30, .7), (70, 190, 3, .38, 2.2))):
        r = np.random.default_rng(40 + k); m = np.zeros((H, W), np.float32); inc = .07
        for _ in range(n):
            x, y = r.uniform(0, W), r.uniform(0, H); q = l * r.uniform(.6, 1.2); v = r.uniform(.4, 1); z = np.zeros((int(q) + 6, int(q * inc) + 12), np.float32); cv2.line(z, (int(q * inc) + 5, 2), (5, int(q) + 2), float(v), g, cv2.LINE_AA); yy = (np.arange(z.shape[0]) + int(y)) % H; xx = (np.arange(z.shape[1]) + int(x)) % W; m[np.ix_(yy, xx)] = np.maximum(m[np.ix_(yy, xx)], z)
        L.append((cv2.GaussianBlur(m, (0, 0), des) * br, (1500, 2300, 3300)[k], inc))
    return L


def lluvia(im, t, fuerza, mascara=None):
    """Lluvia en tres planos de profundidad. mascara (alto x ancho, 0-1) limita dónde se ve."""
    if fuerza <= 0: return
    s = np.zeros((H, W), np.float32)
    for m, v, inc in _estratos(): d = int(v * t); s += np.roll(np.roll(m, d % H, 0), -int(d * inc) % W, 1)
    if mascara is not None: s *= mascara
    s = s[..., None] * fuerza; im += s * (np.float32([.95, .92, .88]) * .95 - im * .45)


_v = None
def acabado(im, n):
    """Curva suave, viñeta y grano fino."""
    global _v
    if _v is None: y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = ((x - W / 2) / (W * .78)) ** 2 + ((y - H * .47) / (H * .68)) ** 2; r = np.random.default_rng(3); _v = (1 - .24 * np.clip(d - .12, 0, 1) ** 1.2)[..., None].astype(np.float32), cv2.GaussianBlur(r.normal(size=(H + 200, W + 200)).astype(np.float32), (0, 0), .7) * .019
    im *= _v[0]; l = im @ np.float32([.114, .587, .299]); im += ((1 - l) ** 2)[..., None] * np.float32([.006, .003, -.003]); im += (l ** 2)[..., None] * np.float32([-.010, 0, .008]); r = np.random.default_rng(n); a, b = r.integers(0, 200, 2); im += _v[1][a:a + H, b:b + W, None]; return im


@lru_cache(4)
def _deg(a, b, fuerza): y = np.arange(H, dtype=np.float32); k = np.clip((y - a) / (b - a), 0, 1); k = k * k * (3 - 2 * k); return (1 - fuerza * k)[:, None, None]
def sombra_sub(im, op=1.0): im *= 1 - (1 - _deg(1240, 1700, .50)) * op; im *= 1 - (1 - _deg(330, 120, .30)) * op


@lru_cache(2)
def _sello(t=150):
    """Sello circular de CHRONAX con una gota."""
    k = 4; n = t * k; im = Image.new("RGBA", (n, n), (*ORO, 0)); d = ImageDraw.Draw(im); c = n / 2
    for r, g in ((.48, .014), (.405, .007)): d.ellipse([c - r * n, c - r * n, c + r * n, c + r * n], outline=(*ORO, 255), width=int(g * n))
    for i in range(60): a = i * np.pi / 30; r0, r1 = (.425, .46) if i % 5 else (.418, .466); d.line([c + np.cos(a) * r0 * n, c + np.sin(a) * r0 * n, c + np.cos(a) * r1 * n, c + np.sin(a) * r1 * n], fill=(*ORO, 255), width=int(n * (.005 if i % 5 else .011)))
    P = []
    for i in range(81): a = np.pi * (i / 40 - 1); q = .165 * n; x = np.sin(a) * q * (np.sin(abs(a) / 2) ** 1.1 if True else 1); P.append((c + x, c + .05 * n - np.cos(a + np.pi) * -1 * 0 + (-.235 * n * np.cos(a / 1) if np.cos(a) > 0 else -.165 * n * np.cos(a))))
    d.polygon(P, fill=(*ORO, 255)); im = im.resize((t, t), Image.LANCZOS); return _capa(im)


def sello(im, x, y, op, t=150): pega(im, _sello(t), x - t / 2, y - t / 2, op)
