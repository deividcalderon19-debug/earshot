"""Tomas de mapa: relieve real (Terrain Tiles y Natural Earth) en perspectiva, con redes, regiones y capas esquemáticas.

Los límites de las áreas culturales son aproximados. Las rutas son ilustrativas y unen sitios abiertos al público; no hay coordenadas en pantalla.
Uso: python tools/tomas_m.py [toma…]
"""
import json, math, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from motor import *
D = R / "data/mapas"; BASES = dict(mexico=(-119, -85, -2, 36.5), norte=(-128, -58, -14, 56), meso=(-107.5, -86.5, 13.5, 24), centro=(-101.5, -95, 16.4, 22.8)); EDO = json.loads((D / "estados.json").read_text())
def dur(n): return next(x["clip"] for x in json.loads((R / "src/data/tomas.json").read_text()) if x["id"] == n)
def my(la): return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.asarray(la, float)) / 2)))
def P3(lo, la, z=0.): return np.array([lo, float(my(la)), z])
def plano(b, w, h):
    """matriz de pixel de textura a plano del mapa (grados de longitud, latitud Mercator)"""
    a, c, d, e = BASES[b]; y0, y1 = my(d), my(e); return np.array([[(c - a) / w, 0, a], [0, -(y1 - y0) / h, y1], [0, 0, 1]])
_b = {}
def base(b):
    if b in _b: return _b[b]
    im = cv2.imread(str(D / f"{b}.jpg"))[..., ::-1].astype(np.float32) / 255; h, w = im.shape[:2]
    if b == "norte": im[740:880, 2360:2480] = im[740:880, 2230:2350]  # tesela sin datos sobre un lago
    t = np.clip(np.maximum((im[..., 0] - im[..., 2] + .02) / .14, (im.min(-1) - .52) / .1), 0, 1); t = cv2.GaussianBlur(t, (0, 0), 1.); lu = (im ** 2.2) @ np.array([.3, .5, .2], np.float32); lf = cv2.GaussianBlur(lu, (0, 0), 40); de = lu / (lf + .02)
    alto = np.clip((im[..., 0] - im[..., 1] - .06) / .12, 0, 1); tie = (np.array([.060, .047, .031], np.float32) * (1 - alto[..., None]) + np.array([.098, .066, .039], np.float32) * alto[..., None]) * np.clip(.10 + 1.05 * de ** 4.2, 0, 4.2)[..., None]
    mar = np.array([.0035, .0105, .0150], np.float32) * (.6 + 5.5 * np.clip(lu, 0, .3))[..., None]; c = tie * t[..., None] + mar * (1 - t[..., None]); cos = np.exp(-((t - .5) / .30) ** 2); c += cos[..., None] * np.array([.030, .085, .085], np.float32) * .8
    A = np.ones((h, w), np.float32)
    if b in ("meso", "centro"): m = int(w * .05); r = np.clip(np.arange(w) / m, 0, 1) * np.clip((w - 1 - np.arange(w)) / m, 0, 1); q = np.clip(np.arange(h) / m, 0, 1) * np.clip((h - 1 - np.arange(h)) / m, 0, 1); A = (q[:, None] * r[None]).astype(np.float32)
    _b[b] = (np.dstack([c, A]).astype(np.float32), plano(b, w, h), t.astype(np.float32)); return _b[b]
def Hom(cam, T):
    K = np.array([[cam.f, 0, cam.w / 2], [0, cam.f, cam.h / 2], [0, 0, 1]]); return K @ cam.M @ np.column_stack([[1, 0, 0], [0, 1, 0], -cam.ojo]) @ T
def tiende(cam, tex, T, bm=cv2.BORDER_CONSTANT): return cv2.warpPerspective(tex, np.linalg.inv(Hom(cam, T)), (cam.w, cam.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=bm, borderValue=(0, 0, 0, 0))
def lejos(cam):
    y, x = np.mgrid[0:cam.h, 0:cam.w].astype(np.float32); d = np.stack([(x - cam.w / 2) / cam.f, (y - cam.h / 2) / cam.f, np.ones_like(x)], -1) @ cam.M.astype(np.float32); return np.where(d[..., 2] < -1e-4, cam.ojo[2] / np.maximum(-d[..., 2], 1e-4), 1e6)
FONDO = np.array([.0030, .0055, .0070], np.float32)
def suelo(cam, bs, capas=()):
    img = np.zeros((cam.h, cam.w, 3), np.float32) + FONDO; L0 = lejos(cam)
    for b in bs:
        x, T, _ = base(b); y = tiende(cam, x, T); a = np.clip(y[..., 3:], 0, 1); img = img * (1 - a) + y[..., :3] * (a if b in ("mexico", "norte") else 1) if b in ("mexico", "norte") else img * (1 - a) + y[..., :3] * a
    for tex, T, f in capas: img = f(img, tiende(cam, tex, T))
    return img, L0
def bruma(img, L0, a, b): k = np.clip((L0 - a) / (b - a), 0, 1)[..., None]; k = k * k * (3 - 2 * k); return img * (1 - k) + FONDO * k
def cam_(c, d, inc, az=0, fov=38, sube=0.):
    """mira (lon, lat) desde una distancia, con inclinación (90 = cenital) y acimut"""
    m = P3(*c); i, a = math.radians(inc), math.radians(az); return Camara(m + d * np.array([-math.sin(a) * math.cos(i), -math.cos(a) * math.cos(i), math.sin(i)]), m + np.array([0, 0, sube]), fov)
def linea(cap, cam, pts, col, g, al=None, cer=False):
    x, y, z = cam(pts); p = np.column_stack([x, y]) * 8; n = len(p)
    if al is None and (z > .01).all(): cv2.polylines(cap, [np.round(p).astype(np.int32)], cer, tuple(float(v) for v in col), max(1, round(g * ESC)), cv2.LINE_AA, 3); return
    for i in range(n - 1 + cer):
        j = (i + 1) % n; a = 1. if al is None else float(al[i])
        if z[i] > .01 and z[j] > .01 and a > .01: cv2.line(cap, tuple(np.round(p[i]).astype(int).tolist()), tuple(np.round(p[j]).astype(int).tolist()), tuple(float(v) * a for v in col), max(1, round(g * ESC)), cv2.LINE_AA, 3)
def arco(a, b, k=.20, n=44):
    a, b = P3(*a), P3(*b); s = np.linspace(0, 1, n)[:, None]; p = a + (b - a) * s; p[:, 2] = 4 * s[:, 0] * (1 - s[:, 0]) * np.linalg.norm(b - a) * k; return p
def punto(cap, cam, p, r, col, halo=1.):
    x, y, z = cam(p)
    if z < .01: return
    c = (int(x * 8), int(y * 8)); cv2.circle(cap, c, int(r * ESC * 8), tuple(float(v) for v in col), -1, cv2.LINE_AA, 3)
    if halo > 0: cv2.circle(cap, c, int(r * 2.5 * ESC * 8), tuple(float(v) * .5 * halo for v in col), max(1, round(1.6 * ESC)), cv2.LINE_AA, 3)
def anillo(cap, cam, p, r, col, g=2.):
    a = np.linspace(0, 2 * np.pi, 49)[:-1]; linea(cap, cam, p + np.column_stack([r * np.cos(a), r * np.sin(a), a * 0]), col, g, cer=True)
_f = {}
def letra(t, n="Archivo-SemiBold"):
    k = (t, n)
    if k not in _f: _f[k] = ImageFont.truetype(str(R / f"public/fonts/{n}.ttf"), max(6, round(t * ESC)))
    return _f[k]
def rotula(y8, cam, R_):
    """R_: (texto, punto 3D, opacidad, tamaño, color, dx, dy, ancla[, segunda línea])"""
    im = Image.fromarray(y8); cp = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cp); som = Image.new("L", im.size, 0); ds = ImageDraw.Draw(som)
    for r in R_:
        tx, p, al, t, c, dx, dy, an = r[:8]; x, y, z = cam(p)
        if al <= .02 or z < .01: continue
        q = (x + dx * ESC, y + dy * ESC); f = letra(t); a = int(255 * al); ds.text(q, tx, font=f, fill=int(230 * al), anchor=an, stroke_width=round(5 * ESC)); d.text(q, tx, font=f, fill=c + (a,), anchor=an)
        if len(r) > 8: g = letra(t * .62, "IBMPlexMono-Medium"); q2 = (q[0], q[1] + t * .98 * ESC); ds.text(q2, r[8], font=g, fill=int(210 * al), anchor=an, stroke_width=round(4 * ESC)); d.text(q2, r[8], font=g, fill=(216, 206, 188, int(a * .92)), anchor=an)
    s = cv2.GaussianBlur(np.asarray(som), (0, 0), 7 * ESC + .1); k = np.clip(s.astype(np.float32) / 255 * 1.5, 0, .82)[..., None]; y = (np.asarray(im) * (1 - k) + np.array([7, 9, 10]) * k).astype(np.uint8); o = Image.fromarray(y); o.paste(cp, (0, 0), cp); return np.asarray(o)
HUESO, JADE, AZUL, ORO = (243, 235, 221), (127, 224, 188), (168, 221, 247), (244, 221, 166)
SITIOS = {"Paquimé": (-107.95, 30.37), "La Quemada": (-102.82, 22.46), "Guachimontones": (-103.84, 20.70), "Teotihuacan": (-98.84, 19.69), "Monte Albán": (-96.77, 17.04), "El Tajín": (-97.38, 20.45), "La Venta": (-94.04, 18.10), "Palenque": (-92.05, 17.48), "Chichén Itzá": (-88.57, 20.68), "Tamtoc": (-98.81, 21.93), "Tingambato": (-101.86, 19.50), "Altavista": (-103.94, 23.48), "Trincheras": (-111.53, 30.40), "Chaco": (-107.96, 36.06), "Xochicalco": (-99.30, 18.80), "Cañada de la Virgen": (-100.92, 20.86)}
REDES = [("Paquimé", "Altavista"), ("Paquimé", "Trincheras"), ("Paquimé", "Chaco"), ("Altavista", "La Quemada"), ("La Quemada", "Guachimontones"), ("La Quemada", "Cañada de la Virgen"), ("Guachimontones", "Tingambato"), ("Tingambato", "Teotihuacan"), ("Cañada de la Virgen", "Teotihuacan"), ("Teotihuacan", "El Tajín"), ("El Tajín", "Tamtoc"), ("Teotihuacan", "Xochicalco"), ("Xochicalco", "Monte Albán"), ("Teotihuacan", "Monte Albán"), ("Monte Albán", "La Venta"), ("El Tajín", "La Venta"), ("La Venta", "Palenque"), ("Palenque", "Chichén Itzá"), ("Guachimontones", "Altavista"), ("Tamtoc", "La Quemada")]
def linea_red(cap, cam, t, t0, paso=.10, fuerza=1., vel=.42, kz=.2, part=3, redes=REDES, orden=None):
    for i, (a, b) in enumerate(redes):
        ti = t0 + paso * (orden[i] if orden else i); on = rampa(t, ti, ti + .9)
        if on <= 0: continue
        p = arco(SITIOS[a], SITIOS[b], kz); m = max(2, int(len(p) * on)); lz = np.zeros_like(p); al = np.full(m, .85); linea(cap, cam, p[:m], L["jade_claro"] * .8 * fuerza, 3.6, al)
        for q in range(part):
            s = ((t - ti) * vel + q / part + i * .37) % 1.
            if s > on - .02: continue
            for w in range(9):
                e = s - w * .011
                if e > 0: j = e * (len(p) - 1); k = int(j); v = p[k] + (p[min(k + 1, len(p) - 1)] - p[k]) * (j - k); punto(cap, cam, v, 6.5 * (1 - w / 11), L["oro_claro"] * (1.5 * (1 - w / 9) ** 1.5) * fuerza, 0)
def nodos(cap, cam, t, t0, paso=.07, r=6.5, col=None, cuales=None):
    for i, (n, c) in enumerate(SITIOS.items()):
        if cuales and n not in cuales: continue
        on = rampa(t, t0 + i * paso, t0 + i * paso + .45)
        if on > 0: punto(cap, cam, P3(*c), r * on, (col if col is not None else L["hueso"]) * 1.1, 1.); q = ((t - t0 - i * paso) / 2.2) % 1; anillo(cap, cam, P3(*c), .12 + .75 * q, L["jade_claro"] * .55 * (1 - q) * on, 1.6)
def frontera(cap, cam, k=1.):
    for a in EDO["_pais"]:
        if len(a) > 40: linea(cap, cam, np.column_stack([np.array(a)[:, 0], my(np.array(a)[:, 1]), np.zeros(len(a))]), L["oro"] * .30 * k, 1.6, cer=True)

def red1(d):
    def f(i, t):
        u = suave(t / d) * .5 + t / d * .5; c = interp([(-106.0, 26.4), (-102.0, 22.8), (-97.2, 19.9)], u); cam = cam_(c, 33 - 5 * u, 44 + 5 * u, -10 + 22 * u); img, L0 = suelo(cam, ["norte", "mexico"]); cap = np.zeros_like(img); frontera(cap, cam); linea_red(cap, cam, t, .15, .12, vel=.5); nodos(cap, cam, t, 0, .10); img = bruma(img * 1.6, L0, 40, 85) + cap; y = a8(brillo(img, .7, .45), .4, 1.05)
        rot = [("Paquimé", 0), ("La Quemada", .5), ("Guachimontones", .8), ("Teotihuacan", 1.2), ("Monte Albán", 1.6), ("Palenque", 2.0), ("Chichén Itzá", 2.4)]; return rotula(y, cam, [(n, P3(*SITIOS[n]), rampa(t, .25 + a, .7 + a), 34, HUESO, 20, -10, "lm") for n, a in rot])
    return f

def estado(cap, cam, img, n, on, col, alto=.22):
    a = np.array(max(EDO[n], key=len)); z = alto * on; p = np.column_stack([a[:, 0], my(a[:, 1]), np.zeros(len(a))]); q = p + [0, 0, z]; x, y, d = cam(q); m = np.zeros(img.shape[:2], np.float32); cv2.fillPoly(m, [np.round(np.column_stack([x, y]) * 8).astype(np.int32)], 1., cv2.LINE_AA, 3); x0, y0, _ = cam(p); m0 = np.zeros_like(m); cv2.fillPoly(m0, [np.round(np.column_stack([x0, y0]) * 8).astype(np.int32)], 1., cv2.LINE_AA, 3)
    s = cv2.GaussianBlur(m0, (0, 0), 14 * ESC); img = img * (1 - .55 * on * np.clip(s - m, 0, 1))[..., None]
    for k in range(6): linea(cap, cam, p + [0, 0, z * k / 6], col * .10 * on, 2, cer=True)
    linea(cap, cam, q, col * 1.25 * on, 3.4, cer=True); lu = (img @ np.array([.3, .5, .2], np.float32))[..., None]; return img * (1 - .72 * m[..., None] * on) + (lu * 3.4 + .012) * col * (m * on)[..., None]
def mapa_tab(d):
    def f(i, t):
        u = suave2(t / d * .92 + .06); c = interp([(-98.2, 20.4), (-93.4, 18.9), (-92.6, 18.15)], u); D_ = 21 * (1 - u) + 6.6 * u; cam = cam_(c, D_, 58 - 8 * u, -4 + 14 * u); img, L0 = suelo(cam, ["mexico", "meso"]); cap = np.zeros_like(img); frontera(cap, cam); img = bruma(img * 1.55, L0, D_ * 1.25, D_ * 3); on = rampa(t, .35, 1.15); img = estado(cap, cam, img, "Tabasco", on, L["jade_claro"]); y = a8(brillo(img + cap, .55, .5), .4, 1.05); return rotula(y, cam, [("Tabasco", P3(-92.65, 17.98, .22), rampa(t, .5, 1.), 66, HUESO, 0, 0, "mm")])
    return f
def mapa_cam(d):
    def f(i, t):
        u = suave(t / d); c = interp([(-91.2, 18.4), (-90.2, 18.75)], u); D_ = 8.2 - .9 * u; cam = cam_(c, D_, 50, 10 + 5 * u); img, L0 = suelo(cam, ["mexico", "meso"]); cap = np.zeros_like(img); frontera(cap, cam); img = bruma(img * 1.55, L0, D_ * 1.25, D_ * 3); img = estado(cap, cam, img, "Tabasco", 1 - .6 * rampa(t, .1, .7), L["jade"], .12); img = estado(cap, cam, img, "Campeche", rampa(t, .15, .85), L["jade_claro"]); y = a8(brillo(img + cap, .55, .5), .4, 1.05); return rotula(y, cam, [("Campeche", P3(-90.4, 18.75, .22), rampa(t, .3, .75), 66, HUESO, 0, 0, "mm")])
    return f

def dentro(lo, la, _c={}):
    if "m" not in _c:
        m = np.zeros((1200, 1700), np.uint8)
        for a in EDO["_pais"]: q = np.array(a); cv2.fillPoly(m, [np.round(np.column_stack([(q[:, 0] + 119) * 50, (36 - q[:, 1]) * 50])).astype(np.int32)], 1)
        _c["m"] = m
    x, y = int((lo + 119) * 50), int((36 - la) * 50); return 0 <= x < 1700 and 0 <= y < 1200 and _c["m"][y, x] > 0
def bases(d):
    """conteos simulados por celda: la altura no representa registros reales"""
    r = np.random.default_rng(8); s = .43; hx = []; gx = [(r.uniform(-113, -88), r.uniform(16, 30), r.uniform(1.2, 2.8), r.uniform(.4, 1.)) for _ in range(26)]
    for j in range(-2, 60):
        for i in range(-2, 60):
            lo = -118 + i * s * 1.732 + (j % 2) * s * .866; y = float(my(14)) + j * s * 1.5; la = float(np.degrees(2 * np.arctan(np.exp(np.radians(y))) - np.pi / 2))
            if dentro(lo, la): v = sum(k * math.exp(-((lo - a) ** 2 + (la - b) ** 2) / e ** 2) for a, b, e, k in gx) * r.uniform(.5, 1.3); hx.append((lo, y, min(1.6, v)))
    hx = np.array(hx); an = np.radians(np.arange(6) * 60 + 30); lx = np.column_stack([np.cos(an), np.sin(an)]) * s * .84; vm = np.quantile(hx[:, 2], .82)
    def f(i, t):
        u = t / d; c = interp([(-104.8, 24.6), (-101.4, 21.7)], suave(u) * .6 + u * .4); D_ = 24 - 6.5 * u; cam = cam_(c, D_, 40, -18 + 26 * u); img, L0 = suelo(cam, ["norte", "mexico"]); cap = np.zeros_like(img); img = bruma(img * 1.1, L0, 27, 55); o = np.argsort(-np.linalg.norm(np.column_stack([hx[:, 0], hx[:, 1]]) - cam.ojo[:2], axis=1)); foco = rampa(t, 1.9, 2.8)
        for k in o:
            lo, y, v = hx[k]; on = suave2((t - .05 - .045 * (lo + 118) * .9) / .8); h = v * 1.75 * on + .02
            if on <= 0: continue
            p = np.column_stack([lo + lx[:, 0], y + lx[:, 1]]); q = np.vstack([np.column_stack([p, np.zeros(6)]), np.column_stack([p, np.full(6, h)])]); X, Y, z = cam(q)
            if z.min() < .1: continue
            Q = np.round(np.column_stack([X, Y]) * 8).astype(np.int32); alto = v > vm; g = min(1, v / 1.5); col = L["azul"] * (1 - g) + L["jade_claro"] * g; col = col * (1 - foco * (.72 if not alto else .97)) + (L["oro"] * .62 * foco if alto else 0); fz = np.exp(-max(0, z.mean() - 24) / 14)
            for m in range(6):
                n = (m + 1) % 6; no = np.array([math.cos(an[m] + math.pi / 6), math.sin(an[m] + math.pi / 6)])
                if (cam.ojo[:2] - p[m]) @ no > 0: cv2.fillConvexPoly(img, Q[[m, n, n + 6, m + 6]], tuple(float(e) for e in (col * (.10 + .20 * max(0, no @ np.array([.7, -.7]))) * fz + FONDO)), cv2.LINE_AA, 3)
            cv2.fillConvexPoly(img, Q[6:], tuple(float(e) for e in (col * (.34 + .30 * g) * fz + FONDO)), cv2.LINE_AA, 3)
        return a8(brillo(img * 1.5, .5, .55), .4, 1.05)
    return f

def intercambio(d):
    OT, XO = (-98.75, 19.70), (-99.06, 19.25); r = np.random.default_rng(3)
    def f(i, t):
        u = suave(t / d) * .6 + t / d * .4; c = interp([(-98.93, 19.46), (-98.93, 19.32)], u); D_ = 2.45 - .55 * u; cam = cam_(c, D_, 50 - 6 * u, -28 + 30 * u); img, L0 = suelo(cam, ["mexico", "centro"]); cap = np.zeros_like(img); img = bruma(img * 1.7, L0, D_ * 1.35, D_ * 3.4); p = arco(OT, XO, .34, 60); on = rampa(t, .5, 1.6); m = max(2, int(60 * on)); linea(cap, cam, p[:m], L["azul_claro"] * .9, 3.2, np.full(m, 1.)); sm = p.copy(); sm[:, 2] = 0; linea(cap, cam, sm[:m], L["azul"] * .28, 2.4, np.full(m, 1.))
        for q in range(4):
            s = (t * .36 + q / 4) % 1
            if s < on:
                j = s * 59; k = int(j); v = p[k] + (p[min(k + 1, 59)] - p[k]) * (j - k); X, Y, z = cam(v); g = t * 2.2 + q; pts = np.array([(math.cos(g + a) * w, math.sin(g + a) * w * .72) for a, w in ((0, 1.35), (1.1, .8), (2.4, 1.), (3.6, 1.2), (5.0, .75))]) * 15 * ESC + [X, Y]; cv2.fillPoly(cap, [np.round(pts * 8).astype(np.int32)], tuple(float(e) for e in L["azul_claro"] * .5), cv2.LINE_AA, 3); cv2.polylines(cap, [np.round(pts * 8).astype(np.int32)], True, tuple(float(e) for e in L["hueso"] * 1.3), max(1, round(2 * ESC)), cv2.LINE_AA, 3)
        for (c_, t0) in ((OT, .1), (XO, 1.3)): o = rampa(t, t0, t0 + .4); punto(cap, cam, P3(*c_), 8 * o, L["hueso"] * 1.2, 1) if o > 0 else 0; w = (t * .6) % 1; anillo(cap, cam, P3(*c_), .02 + .07 * w, L["azul_claro"] * .7 * (1 - w) * o, 2)
        y = a8(brillo(img + cap, .6, .5), .4, 1.05); return rotula(y, cam, [("Otumba", P3(*OT), rampa(t, .2, .6), 46, HUESO, 0, -84, "mm", "fuente de obsidiana"), ("Xochimilco", P3(*XO), rampa(t, 1.5, 1.9), 46, HUESO, 0, 46, "mm", "142 obsidianas analizadas")])
    return f

# Áreas culturales: contornos aproximados a partir de Kirchhoff (1943 y 1954), recortados con la costa
AREAS = {"Mesoamérica": ([(-108.9, 25.6), (-106.6, 24.6), (-104.9, 23.4), (-103.4, 23.3), (-102.3, 21.6), (-101.0, 20.6), (-99.6, 20.9), (-98.9, 22.0), (-97.4, 22.9), (-95.6, 21.4), (-95.0, 19.2), (-94, 18.9), (-92.3, 19.4), (-91.4, 21.4), (-88.6, 22.4), (-86.0, 21.9), (-87.0, 18.6), (-87.6, 16.4), (-86.2, 15.0), (-84.9, 12.6), (-84.6, 10.2), (-86.6, 9.8), (-88.2, 12.2), (-90.8, 13.2), (-94.3, 15.2), (-97, 15.0), (-100.5, 16.2), (-104, 18.2), (-106.4, 20.2), (-106.6, 22.4), (-108.4, 24.4)], L["jade"], JADE, (-97.3, 17.6)),
         "Aridoamérica": ([(-117.6, 32.8), (-115.0, 32.2), (-113.2, 30.6), (-111.4, 29.2), (-110.3, 27.4), (-108.9, 25.6), (-106.6, 24.6), (-104.9, 23.4), (-103.4, 23.3), (-102.3, 21.6), (-101.0, 20.6), (-99.6, 20.9), (-98.9, 22.0), (-97.2, 22.9), (-96.4, 25.6), (-96.2, 28.4), (-98.4, 30.6), (-101.6, 31.8), (-104.2, 31.6), (-105.6, 29.4), (-106.6, 27.6), (-108.2, 27.4), (-109.4, 27.2), (-110.2, 27.2), (-111.6, 27.0), (-112.4, 25.2), (-110.8, 22.8), (-108.9, 22.7), (-110.4, 24.8), (-112.2, 24.0), (-113.4, 26.4), (-115.8, 27.6), (-116.8, 31.0)], L["oro"], ORO, (-101.9, 27.2)),
         "Oasisamérica": ([(-115.0, 32.2), (-113.2, 30.6), (-111.4, 29.2), (-110.3, 27.4), (-109.4, 27.2), (-108.2, 27.4), (-106.6, 27.6), (-105.6, 29.4), (-104.2, 31.6), (-103.6, 34.4), (-103.8, 37.0), (-106.2, 38.8), (-110.4, 39.6), (-113.6, 38.6), (-114.9, 35.8)], L["azul"], AZUL, (-109.3, 34.2))}
def _areas():
    x, T, t = base("norte"); h, w = t.shape; h2, w2 = h // 2, w // 2; Ti = np.linalg.inv(plano("norte", w2, h2)); tt = cv2.resize(t, (w2, h2), interpolation=cv2.INTER_AREA); S_ = []; C = {}
    for n, (p, col, _, _) in AREAS.items():
        q = np.array(p, float); q = np.column_stack([q[:, 0], my(q[:, 1]), np.ones(len(q))]); k = len(q); s = np.linspace(0, k, k * 14, endpoint=False); j = s.astype(int); f = (s - j)[:, None]; p0, p1, p2, p3 = q[j - 1], q[j], q[(j + 1) % k], q[(j + 2) % k]; c = .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3); C[n] = np.column_stack([c[:, 0], c[:, 1], c[:, 0] * 0]); m = np.zeros((h2, w2), np.float32); cv2.fillPoly(m, [np.round((Ti @ c.T).T[:, :2] * 8).astype(np.int32)], 1., cv2.LINE_AA, 3); S_.append(m)
    a, b, c = S_; b = np.clip(b - a - c, 0, 1); c = np.clip(c - a, 0, 1); M = [m * tt for m in (a, b, c)]; bl = lambda m, s: cv2.GaussianBlur(m, (0, 0), s) / np.maximum(cv2.GaussianBlur(tt, (0, 0), s), .15) * tt; dur_, me, bla = np.dstack(M), np.dstack([bl(m, 22) for m in M]), np.dstack([bl(m, 62) for m in M]); bd = np.dstack([np.clip(cv2.GaussianBlur(m, (0, 0), 1.2) * (1 - cv2.GaussianBlur(m, (0, 0), 1.2)) * 4, 0, 1) for m in M]); return [np.ascontiguousarray(v.astype(np.float32)) for v in (dur_, me, bla, bd)], plano("norte", w2, h2), C
def areas(d, solo_red=False):
    (m0, m1, m2, bd), T, C = _areas(); CO = np.stack([L["jade"] * 1.15, L["oro"] * .85, L["azul"] * .95]); r = np.random.default_rng(2); orden = [int(v) for v in np.argsort(np.argsort(r.random(len(REDES))))]
    A0 = [4.75, 5.70, 6.55]  # entrada de cada nombre en la narración
    def f(i, t):
        if solo_red: u = t / d; c = interp([(-106.2, 27.2), (-103.0, 22.6), (-99.6, 19.6)], suave(u) * .5 + u * .5); D_ = 13.5 - 3 * u; cam = cam_(c, D_, 37, -34 + 30 * u); q = 1.; kt = t + 20
        else:
            u = suave2((t - 7.8) / 8.4); v = t / 7.8 if t < 7.8 else 1; c = interp([(-100.2, 22.6), (-99.9, 23.0)], v) * (1 - u) + np.array((-101.4, 22.0)) * u; D_ = (77 - 5 * v) * (1 - u) + 34 * u; cam = cam_(c, D_, 62 - 16 * u, -3 + 3 * v - 12 * u); q = suave2((t - 7.9) / 4.6); kt = t
        img, L0 = suelo(cam, ["norte"] if D_ > 30 else ["norte", "mexico"]); img = img * 1.5; on = np.array([1. if solo_red else rampa(kt, a, a + .5) for a in A0], np.float32); w0, w1, w2 = max(0, 1 - 2 * q), 1 - abs(2 * q - 1), max(0, 2 * q - 1); M = sum(w * tiende(cam, m, T) for w, m in ((w0, m0), (w1, m1), (w2, m2)) if w > .003); lu = (img @ np.array([.3, .5, .2], np.float32))[..., None]
        k = np.clip(M * on, 0, 1); tinte = (k @ CO); s = np.clip(k.sum(-1, keepdims=True), 0, 1); f_ = .74 - .14 * q; img = img * (1 - f_ * s) + tinte * (lu * 3.0 + .014) * f_ * 1.25; cap = np.zeros_like(img); li = 0 if solo_red else (1 - rampa(t, 7.9, 9.6))
        if li > 0: B = tiende(cam, bd, T); tr = rampa(t, 1.7, 3.6); cap += (B * ((.30 * tr + .9 * on) * li)) @ CO * .8
        frontera(cap, cam, .5); t0 = -9 if solo_red else 9.6; linea_red(cap, cam, t, t0, .16 if not solo_red else 0, vel=.26 if solo_red else .34, part=4 if solo_red else 3, orden=orden); nodos(cap, cam, t, t0, .08, r=7 if solo_red else 5)
        img = bruma(img, L0, D_ * 1.3, D_ * 2.7) + cap; y = a8(brillo(img, .6, .5), .4, 1.05); R_ = []
        if solo_red: R_ = [(n, P3(*SITIOS[n]), rampa(t, a, a + .5), 36, HUESO, 22, -14, "lm") for n, a in (("Paquimé", 0), ("Altavista", .3), ("La Quemada", .7), ("Guachimontones", 1.0), ("Tingambato", 1.5), ("Teotihuacan", 1.8))]
        else:
            for (n, (_, _, c8, pos)), a in zip(AREAS.items(), A0): R_.append((n, P3(*pos), rampa(t, a, a + .4) * (1 - rampa(t, 8.0, 9.2)), 50, c8, 0, 0, "mm"))
        return rotula(y, cam, R_)
    return f
def redes(d): return areas(d, True)
G = dict(red1=red1, mapa_tab=mapa_tab, mapa_cam=mapa_cam, bases=bases, intercambio=intercambio, areas=areas, redes=redes)
if __name__ == "__main__":
    for n in sys.argv[1:] or G: toma(n, dur(n), G[n](dur(n)))
