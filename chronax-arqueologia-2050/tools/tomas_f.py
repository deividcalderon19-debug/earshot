"""Tomas a partir de fotografías reales e imágenes generadas: encuadre vertical, paralaje por profundidad y etalonaje.

  python tools/tomas_f.py sierra1 barro …      (SOLO=0.1,0.5,0.9 ESC=0.5 para revisar)
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
from motor import *
TM = {x["id"]: x for x in json.loads((R / "src/data/tomas.json").read_text())}
FS, GEN, PR = R / "fotos-src", R / "public/img/gen", R / "cache/prof"
_k = {}
def carga(n):
    if n not in _k:
        f = next(p for p in (FS / f"{n}.jpg", FS / f"{n}.jpeg", GEN / f"{n}.jpg") if p.exists()); im = cv2.imread(str(f)); d = cv2.imread(str(PR / f"{f.stem}.png"), -1); d = np.zeros((8, 8), np.float32) if d is None else d.astype(np.float32) / (65535 if d.dtype == np.uint16 else 255); _k[n] = (im[..., ::-1].astype(np.float32) / 255, cv2.resize(d, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR))
    return _k[n]
def encuadre(n, u, cx=.5, cy=.5, z0=1.0, z1=1.08, dx=0., dy=0., prof=.05, lat=.012, ref=.35, giro=0.):
    """cx, cy: centro del encuadre en fracciones de la foto; z: 1 = la foto cubre justo el cuadro; prof: cuánto más se acerca lo próximo"""
    im, d = carga(n); h, w = im.shape[:2]; base = max(W / w, H / h); z = z0 * (z1 / z0) ** u; e = base * z
    if e < .55 and ("m", n) not in _k: _k[("m", n)] = (cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(d, None, fx=.5, fy=.5))
    if ("m", n) in _k and e < .55: im, d = _k[("m", n)]; h, w = im.shape[:2]; base = max(W / w, H / h); e = base * z
    mx, my = W / 2 / e, H / 2 / e; X = lim((cx + dx * (u - .5)) * w, mx, max(w - mx, mx)); Y = lim((cy + dy * (u - .5)) * h, my, max(h - my, my)); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); px, py = (xx + .5 - W / 2) / e, (yy + .5 - H / 2) / e
    if giro: a = math.radians(giro * (u - .5)); px, py = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
    sx, sy = X + px, Y + py
    for _ in range(3): q = (cv2.remap(d, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - ref) * (u - .5); k = 1 + prof * 2 * q; sx = X + px / k - q * lat * 2 * W / e; sy = Y + py / k
    return np.clip(cv2.remap(im, sx - .5, sy - .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101), 0, 1), cv2.remap(d, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (X / w, Y / h, e * w, e * h)
MIRA = dict(natural=dict(sat=.94, con=.10, gana=(1.02, 1.0, .97), som=(.004, .010, .012)), futuro=dict(sat=.86, con=.12, gana=(.99, 1.0, 1.0), som=(.0, .014, .018)), archivo=dict(sat=.0, con=.10, gana=(1.045, 1.0, .925), som=(.012, .010, .006)), calido=dict(sat=.92, con=.10, gana=(1.05, 1.0, .92), som=(.010, .006, .006)), noche=dict(sat=1.0, con=.16, gana=(1.02, 1.0, .96), som=(.0, .006, .010)))
def revela(x, mira="natural", exp=1., vin=.30, i=0, grano=.011, base=True):
    g = MIRA[mira]; x = np.clip(x * exp, 0, 1.4); l = (x @ np.array([.25, .62, .13], np.float32))[..., None]; x = l + (x - l) * g["sat"]; c = np.clip(x, 0, 1); x = x + (c * c * (3 - 2 * c) - x) * g["con"] * 2; x = x * np.array(g["gana"], np.float32) + np.array(g["som"], np.float32) * (1 - l); x = vineta(x, vin)
    r = np.random.default_rng(1000 + i).standard_normal((H // 2, W // 2)).astype(np.float32); x = x + (grano * (3 if mira == "archivo" else 1)) * cv2.resize(r, (W, H))[..., None] * (1.1 - l); return x
def sal(x): return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
def aire8(x, k=.35): return np.clip(x + k * (x - cv2.GaussianBlur(x, (0, 0), 1.5 * max(ESC, .4))), 0, 1.2)
def simple(n, mira="natural", exp=1., vin=.30, **q):
    def hace(dur):
        def f(i, t): u = t / dur; u = .85 * u + .15 * suave(u); x, d, _ = encuadre(n, u, **q); return sal(revela(aire8(x, .25), mira, exp, vin, i))
        return f
    return hace
def funde(a, b, t0, t1):
    """dos encuadres con disolvencia"""
    def hace(dur):
        fa, fb = a(dur), b(dur)
        def f(i, t):
            k = rampa(t, t0, t1)
            if k <= 0: return fa(i, t)
            if k >= 1: return fb(i, t)
            return sal(fa(i, t) / 255. * (1 - k) + fb(i, t) / 255. * k)
        return f
    return hace

def sol1906(dur):
    """la misma pirámide en 1906 y 1922, alineada por la cúspide"""
    P = (("loc_1906_sol", .508, .245, 1351 * .465), ("loc_1922_sol", .405, .315, 1200 * .455)); c = dur - COLA; corte = 1.22
    def uno(n, ax, ay, sem, t):
        im, d = carga(n); h, w = im.shape[:2]; z = 1.06 + .10 * (t / dur); e = W * .485 / sem * z; X, Y = ax * w, ay * h; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); sx = X + (xx + .5 - W * .47) / e; sy = Y + (yy + .5 - H * .27) / e; return cv2.remap(im, sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    def f(i, t):
        k = rampa(t, corte - .28, corte + .28); x = uno(*P[0], t) * (1 - k) + uno(*P[1], t) * k if 0 < k < 1 else uno(*P[int(k)], t); x = revela(x, "archivo", 1.02, .4, i); fl = math.exp(-((t - corte) / .10) ** 2) * .10; return sal((x + fl) * (.25 + .75 * rampa(t, -.1, .35)))
    return f
COLA = .5

def arqueologa(dur):
    """imagen generada; la superficie de la mesa muestra el modelo LiDAR ficticio como lo haría una pantalla"""
    import lidar as LI
    D = LI.puntos(arboles=10); s = D["suelo"].copy(); m = (np.abs(s[:, 0] - 40) < 400) & (np.abs(s[:, 1] - 20) < 430); s, c = s[m], D["csuelo"][m]; s = (s - np.array([40, 60, 8], np.float32)) / 360
    r = np.random.default_rng(0); q = r.permutation(len(s))[:900000]; s, c = s[q], c[q]; pol = np.array([(0, .690), (1, .800), (1, .880), (.72, 1.0), (.28, 1.0), (0, .872)], np.float32)
    def f(i, t):
        u = t / dur; x, d, (X, Y, ew, eh) = encuadre("arqueologa_11", u, .5, .52, 1.02, 1.10, prof=.05, lat=.010); px = lambda p: ((p[0] - X) * ew + W / 2, (p[1] - Y) * eh + H / 2)
        cam = Camara((-.25, -1.95, 1.42), (0, .0, .93), 62); a = math.radians(-38 + 5 * u); g = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], np.float32); p = s @ g.T; p[:, 2] *= .9; on = rampa(t, -.2, .7)
        lz = (c @ np.array([.25, .62, .13], np.float32))[:, None]; kz = np.clip((s[:, 2:3] + .03) / .10, 0, 1); cc = (L["azul"] * (1 - kz) + L["jade_claro"] * kz) * lz ** 1.55 * 24 + c * .8; img, zb = nube(cam, p.astype(np.float32), cc.astype(np.float32), .006, rmax=4); img = brillo(edl(img, zb, 30), .5, .5, 16); mk = np.zeros((H, W), np.float32); cv2.fillPoly(mk, [np.array([px(v) for v in pol], np.int32)], 1., cv2.LINE_AA); mk = cv2.GaussianBlur(mk, (0, 0), 5 * ESC); lum = x.max(-1); mk = mk * np.clip(1.25 - lum * 5.2, 0, 1); mk = cv2.GaussianBlur(mk, (0, 0), 1.2 * ESC)[..., None]
        x = x * (1 - .55 * mk * on) + curva(img) * mk * on; luz = np.exp(-(((np.mgrid[0:H, 0:W][0] / H - .72) / .22) ** 2))[..., None].astype(np.float32); x = x * (1 + .10 * luz * on * np.array([.6, 1.1, 1.0], np.float32)); return sal(revela(aire8(x, .2), "futuro", 1.02, .34, i))
    return f

def nube_foto(n, cx, cy, ancho, z=1.0):
    """convierte el recorte vertical de una foto en nube de puntos usando su profundidad estimada"""
    im, d = carga(n); h, w = im.shape[:2]; a = ancho * w; b = a * 16 / 9
    if b > h: b = h; a = b * 9 / 16
    x0, y0 = lim(cx * w - a / 2, 0, w - a), lim(cy * h - b / 2, 0, h - b); NX = int(1080 * 1.0); NY = int(NX * 16 / 9); u, v = np.meshgrid((np.arange(NX) + .5) / NX, (np.arange(NY) + .5) / NY); u, v = u.astype(np.float32), v.astype(np.float32); mx, my = x0 + u * a, y0 + v * b
    c = np.clip(cv2.remap(im, mx, my, cv2.INTER_CUBIC), 0, 1); p = cv2.remap(d, mx, my, cv2.INTER_LINEAR); return u, v, c, p
def digital(dur):
    """la fotografía actual se convierte en nube de puntos"""
    u, v, c, p = nube_foto("teotihuacan", .60, .5, .5); cielo = (p.ravel() < .035); p = np.maximum(p, .035); D0, f0 = 2.0, 1 / math.tan(math.radians(25)); zz = D0 / (.40 + .75 * p); y = (1 - 2 * v) * zz / f0; x = (2 * u - 1) * (9 / 16) * zz / f0; P = np.stack([x, zz, y], -1).reshape(-1, 3).astype(np.float32); cl = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).reshape(-1, 3).astype(np.float32); lu = cl @ np.array([.25, .62, .13], np.float32); vv = v.ravel(); r = np.random.default_rng(2).random(len(P)).astype(np.float32); borde = np.clip(1 - np.minimum(np.minimum(u.ravel(), 1 - u.ravel()) / .16, np.minimum(vv, 1 - vv) / .10), 0, 1)
    az = (L["azul"][None] * (1 - vv[:, None]) + L["jade_claro"][None] * vv[:, None]) * (.07 + 3.4 * lu[:, None] ** 1.15); ini = 1 - vv + .06 * r
    def f(i, t):
        q = suave2((t - .5) / (dur - .7)); k = np.clip((q * 1.5 - (1 - ini)) / .16, 0, 1)[:, None]; bd = np.exp(-(((q * 1.5 - (1 - ini)) - .08) / .035) ** 2)[:, None]; col = cl * (1 - k) + az * k + bd * L["azul_claro"] * .7 * (q > 0) * (q < .98); viv = ~cielo | (r > k[:, 0] * .985); viv &= (r * .999 > k[:, 0] * np.where(cielo, .97, .60 + .40 * borde)); viv &= (r > borde * q * 1.02); a = q * .30; ojo = np.array([1.35 * math.sin(a), 3.1 - 3.1 * math.cos(a) + .10 * q, .34 * q]); cam = Camara(ojo, (0, 3.1, .05 * q), 50); pp = P[viv]; img, zb = nube(cam, pp, col[viv].astype(np.float32), .0017 * (1 - .35 * q), cerca=.05, rmax=6)
        hueco = (zb > 1e8); img[hueco] = np.array([.004, .008, .010], np.float32); y = np.clip(np.where(img <= .0031308, img * 12.92, 1.055 * np.maximum(img, 1e-7) ** (1 / 2.4) - .055), 0, 1.3); g = cv2.GaussianBlur(np.maximum(y - .75, 0), (0, 0), 14 * ESC); return sal(revela(y + .5 * g * q, "natural", 1.0, .3, i))
    return f
def panel(dur):
    """gemelo digital de un panel: la fotografía real, llevada a relieve, con una retícula de monitoreo simulada"""
    u, v, c, p = nube_foto("rupestre_1", .50, .5, .40); p = cv2.GaussianBlur(p, (0, 0), 2); det = c.mean(-1); rel = .20 * p + .035 * (det - cv2.GaussianBlur(det, (0, 0), 24)); x = (2 * u - 1) * 9 / 16; y = 1 - 2 * v; P = np.stack([x, -rel, y], -1).reshape(-1, 3).astype(np.float32); cl = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).reshape(-1, 3).astype(np.float32); rj = np.clip((c[..., 0] - c[..., 1] * 1.18 - .05) * 9, 0, 1).ravel()[:, None]
    lu = (cl @ np.array([.25, .62, .13], np.float32))[:, None]; tec = (L["azul"] * .35 + lin("#4C6A70") * .8) * (.04 + 1.7 * lu ** 1.15); tec = tec * (1 - rj) + (lin("#E8B070") * (.10 + 1.9 * lu)) * rj; xr, yr = x.ravel(), y.ravel()
    def f(i, t):
        q = t / dur; a = -.36 + .50 * suave(q); on = -1.15 + 2.5 * suave((t - .15) / (dur - .6)); k = np.clip((on - (xr * .9 + yr * .45)) / .05, 0, 1)[:, None]; bd = np.exp(-((on - (xr * .9 + yr * .45)) / .012) ** 2)[:, None]; col = cl * (1 - k) + tec * k + bd * L["azul_claro"] * 1.2; cam = Camara((2.05 * math.sin(a), -2.05 * math.cos(a), .10), (0, -.06, 0), 43 - 2 * q); img, zb = nube(cam, P, col.astype(np.float32), .0016, cerca=.05, rmax=6); img[zb > 1e8] = np.array([.004, .008, .010], np.float32); img = edl(img, zb, 26); y_ = np.clip(np.where(img <= .0031308, img * 12.92, 1.055 * np.maximum(img, 1e-7) ** (1 / 2.4) - .055), 0, 1.3); return sal(revela(y_, "natural", 1.05, .36, i))
    return f

AR = dict(cx=.60, cy=.5, z=1.0)
def teo_ra(dur):
    """fotografía actual y, dentro de la ventana de realidad aumentada, la reconstrucción vista desde el mismo punto"""
    from exr import lee, tono
    rgb, a, dep = lee(R / "cache/claves/teo_foto/k_0.exr"); aj = json.loads((R / "cache/claves/teo_foto/recorte.json").read_text()); rgb = np.minimum(rgb, 12) * 2.0; z = np.minimum(dep, 9000); ha = np.where(dep > 9e4, 0, (1 - np.exp(-np.maximum(z - 250, 0) / 9000)) * .8)[..., None]; rgb = rgb * (1 - ha) + np.array([1.0, .86, .68], np.float32) * ha; r8 = np.clip(tono(rgb), 0, 1).astype(np.float32); hr, wr = r8.shape[:2]
    def f(i, t):
        u = t / dur; x, d, (X, Y, ew, eh) = encuadre("teotihuacan", u, .615, .5, 1.0, 1.07, prof=.0, lat=0.); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); fx, fy = X + (xx + .5 - W / 2) / ew, Y + (yy + .5 - H / 2) / eh; g = cv2.remap(r8, (fx - aj["x0"]) / (aj["x1"] - aj["x0"]) * wr - .5, fy * hr - .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        abre = suave2((t - .55) / .9); crece = suave2((t - 2.5) / 1.5); ax = W * (.36 + .30 * crece) * abre; ay = H * (.215 + .36 * crece) * abre; x0 = W * (.5 + .03 * math.sin(t * .9) * (1 - crece)); y0 = H * (.365 + .10 * crece); rad = 34 * ESC; qx, qy = np.abs(xx - x0) - ax + rad, np.abs(yy - y0) - ay + rad; sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad; m = np.clip(.5 - sd, 0, 1)[..., None] * (abre > .01); bo = np.exp(-(sd / (2.4 * ESC)) ** 2)[..., None] * (abre > .01); halo = np.exp(-np.maximum(sd, 0) / (26 * ESC))[..., None] * .16 * abre
        x = revela(aire8(x, .2), "natural", 1.0, .3, i); g = revela(g, "natural", 1.04, .3, i); s = x * (1 - .30 * abre * (1 - m)) * (1 - m) + g * m; s = s + (bo * .8 + halo * (1 - m)) * np.array([.55, .90, .98], np.float32); return sal(s)
    return f

def aguada(dur):
    corte = 1.75
    A = simple("aguada_lidar", "natural", 1.0, .30, cx=.42, cy=.5, z0=1.03, z1=1.10, dx=.05, prof=.03)
    im, _ = carga("aguada_mapa"); aj = json.loads((R / "data/ajuste_aguada.json").read_text())
    def B(i, t):
        q = suave2((t - corte + .4) / (dur - corte)); cx = aj["cx0"] + (aj["cx1"] - aj["cx0"]) * q; cy = aj["cy0"] + (aj["cy1"] - aj["cy0"]) * q; al = aj["h0"] * (aj["h1"] / aj["h0"]) ** q; e = H / al; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x = cv2.remap(im, cx + (xx - W / 2) / e, cy + (yy - H / 2) / e, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(.03, .04, .04)); on = rampa(t, 3.0, 3.9); vd = cv2.GaussianBlur(np.clip((np.minimum(x[..., 1] - x[..., 0] * 1.0, x[..., 1] - x[..., 2] * 1.35) - .005) / .05, 0, 1).astype(np.float32), (0, 0), 2 * ESC); x = x * (1 - .66 * on * (1 - vd))[..., None]; y8 = sal(revela(x, "natural", .92, .34, i, .006))
        if on <= 0: return y8
        # cota de la plataforma principal: 1 413 m de norte a sur (Inomata et al. 2020)
        k = im.shape[1] / 1500.; pn, ps = np.array([979 + 76, 658.]) * k, np.array([957 + 76, 803.]) * k; pr = lambda p: np.array([W / 2 + (p[0] - cx) * e, H / 2 + (p[1] - cy) * e]); a, b = pr(pn), pr(ps); m = (a + b) / 2; a, b = m + (a - m) * on, m + (b - m) * on; n = np.array([b[1] - a[1], a[0] - b[0]]); n = n / (np.linalg.norm(n) + 1e-6) * 22 * ESC; P_ = lambda q: tuple(np.round(q * 8).astype(int).tolist())
        for g, c in ((11, (10, 14, 16)), (5, (255, 236, 196))):
            for p, q in ((a, b), (a - n, a + n), (b - n, b + n)): cv2.line(y8, P_(p), P_(q), c, max(1, round(g * ESC)), cv2.LINE_AA, 3)
        d = ImageDraw.Draw(I := Image.fromarray(y8)); ft = ImageFont.truetype(str(R / "public/fonts/Archivo-Ancha.ttf"), round(74 * ESC)); o = rampa(t, 3.5, 3.9)
        if o > 0: L_ = Image.new("RGBA", I.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L_); q = m + np.array([42 * ESC, 0]); d.text(tuple(q), "1.4 km", font=ft, fill=(255, 240, 208, int(255 * o)), anchor="lm", stroke_width=round(7 * ESC), stroke_fill=(10, 14, 16, int(235 * o))); I.paste(L_, (0, 0), L_)
        return np.asarray(I)
    def f(i, t):
        k = rampa(t, corte - .35, corte + .35)
        return A(dur)(i, t) if k <= 0 else B(i, t) if k >= 1 else sal(A(dur)(i, t) / 255. * (1 - k) + B(i, t) / 255. * k)
    return f

def atardecer(dur):
    """la arqueóloga mira un valle generado y vacío; sobre él se dibuja, en alambre, nuestro modelo de Teotihuacan"""
    import tomas_b as B
    n = "atardecer_121"; q = dict(z0=1.02, z1=1.12, prof=.07, lat=.012); im, d = carga(n); h, w = d.shape
    cerca = cv2.erode((d > .22).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    loma = np.interp(xx[0], (0, 150, 367, 610, 768), (888, 840, 788, 716, 694))[None]; m = (1 - cerca) * np.clip((loma - yy) / 10, 0, 1) * np.clip((yy - 492) / 22, 0, 1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.4); _k["_valle"] = (np.repeat(m[..., None], 3, 2), d)
    esc, x0, y0 = .80, .165, .1395                                                  # tamaño y posición del modelo dentro de la foto
    def f(i, t):
        u = t / dur; u = .85 * u + .15 * suave(u); x, _, (cx, cy, ew, eh) = encuadre(n, u, **q); mk = encuadre("_valle", u, **q)[0][..., :1]
        lw = round(esc * ew); lh = round(lw * 16 / 9); img, dep, C = B.T("teo_vuelo").vista("", .004 + .035 * t / dur, lh, lw); X, Y, Z = B.K.mundo(dep, C); bn = (np.minimum(img, 12) @ np.array([.25, .62, .13], np.float32)); ln = B.lineas(dep); cielo = dep > 9e4
        g = np.clip(np.log2(np.maximum(dep / C[12] * 3.4, .3)), -1, 4); p = 2. ** np.ceil(g); pts = ((np.abs((X / p) % 1 - .5) < .25) & (np.abs((Y / p + Z / p) % 1 - .5) < .25)).astype(np.float32); pts = cv2.GaussianBlur(pts, (0, 0), .6 * ESC)
        di = np.hypot(X, Y - 200); s = rampa(t, .55, 3.1); fr = 120 + 2300 * s; on = np.clip((fr - di) / 160, 0, 1); br = np.exp(-((di - fr) / 60) ** 2) * (1 - s) * min(1, s * 8); lej = np.clip(1.25 - di / 2100, 0, 1); kk = np.clip(Z / 45, 0, 1)[..., None]
        v = np.linspace(0, 1, lw, dtype=np.float32)[None]; lado = np.clip(v / .16, 0, 1) * np.clip((1 - v) / .10, 0, 1)
        capa = (L["azul_claro"] * (1 - kk) + L["oro_claro"] * 1.25 * kk) * ((pts * (.22 + 1.2 * bn) + ln * 1.15) * lej * on + br * .5)[..., None]; capa = np.where(cielo[..., None], 0, capa) * lado[..., None]; sol = (on * lej * lado * ~cielo).astype(np.float32)
        s2 = rampa(t, 1.5, 4.0); on2 = np.clip((120 + 2300 * s2 - di) / 420, 0, 1) * min(1, s2 * 6); fan = np.clip(1 - np.exp(-np.minimum(img, 12) * 1.5), 0, 1) ** (1 / 2.2) * np.array([1.06, .92, .76], np.float32); fan = np.concatenate([fan, (on2 * np.clip(1.5 - di / 1900, 0, 1) * lado * ~cielo)[..., None]], -1).astype(np.float32)
        A = np.float32([[1, 0, W / 2 + (x0 - cx) * ew], [0, 1, H / 2 + (y0 - cy) * eh]]); capa = cv2.warpAffine(capa.astype(np.float32), A, (W, H)); sol = cv2.warpAffine(sol, A, (W, H))[..., None]; fan = cv2.warpAffine(fan, A, (W, H)); q2 = fan[..., 3:] * mk * .72
        y = x * (1 - .42 * sol * mk); y = y * (1 - q2) + fan[..., :3] * .80 * q2; y = y + np.clip(brillo(capa, .5, .35, 16), 0, 1.6) * mk * (.95 - .45 * q2 / .72) * (1 - .35 * y)
        return sal(revela(aire8(y, .25), "calido", 1.0, .30, i))
    return f
G = dict(sol1906=sol1906, arqueologa=arqueologa, digital=digital, panel=panel, teo_ra=teo_ra, aguada=aguada,
         excava=simple("linne_146", "archivo", 1.0, .36, cx=.5, cy=.50, z0=1.16, z1=1.27, prof=.07, lat=.012),
         valeriana=simple("val_foto_home", "natural", .97, .34, cx=.53, cy=.47, z0=1.36, z1=1.22, dx=-.05, prof=0, lat=0),
         tiestos=simple("tiestos_91", "futuro", 1.04, .3, z0=1.02, z1=1.12, prof=.06), campo=simple("campo_73", "natural", 1.12, .30, cx=.52, z0=1.02, z1=1.12, prof=.07, lat=.014),
         laboratorio=simple("laboratorio_21", "futuro", .94, .34, z0=1.02, z1=1.11, prof=.06), equipo=simple("equipo_32", "futuro", .95, .34, z0=1.02, z1=1.12, prof=.05),
         chichen=simple("chichen_aereo", "natural", .97, .30, cx=.67, cy=.75, z0=1.62, z1=1.78, dx=-.02, prof=.03),
         quemada=simple("quemada_1", "calido", 1.0, .30, cx=.5, cy=.5, z0=1.03, z1=1.13, prof=.06, lat=.012), centro=simple("teotihuacan", "natural", 1.0, .30, cx=.62, cy=.5, z0=1.10, z1=1.02, prof=.05, dx=.05), occidente=simple("guachi_1", "natural", 1.04, .30, cx=.46, cy=.5, z0=1.03, z1=1.11, prof=.06, dx=.04), norte=simple("paquime_4", "calido", .98, .30, cx=.42, cy=.5, z0=1.03, z1=1.10, prof=.06, dx=.04),
         tingambato=simple("tingambato_3", "natural", 1.0, .30, cx=.60, cy=.45, z0=1.03, z1=1.13, prof=.05, dx=.05), estudiantes=simple("estudiantes_41", "futuro", 1.08, .34, z0=1.02, z1=1.10, prof=.05),
         barro=simple("tequio6", "natural", .98, .32, cx=.30, cy=.5, z0=1.02, z1=1.12, prof=.05, dx=.10), ekbalam=simple("ekbalam_1", "natural", 1.0, .32, cx=.56, cy=.30, z0=1.72, z1=1.86, prof=.05, dx=.03), ekbalam2=simple("ekbalam_2", "natural", 1.0, .30, cx=.42, cy=.5, z0=1.03, z1=1.12, prof=.05, dx=.06),
         comunidad=simple("comunidad_53", "calido", 1.0, .30, z0=1.02, z1=1.12, prof=.06), topografa=simple("topografa_61", "natural", .98, .30, z0=1.03, z1=1.12, prof=.07, lat=.014), taller=simple("taller_81", "calido", .98, .30, z0=1.03, z1=1.11, prof=.05),
         ciudad=funde(simple("izta", "natural", 1.0, .30, cx=.42, cy=.5, z0=1.03, z1=1.10, prof=0, lat=0, dx=.06), simple("ciudad_dia", "noche", 1.7, .24, cx=.47, cy=.47, z0=1.5, z1=1.1, prof=0, lat=0, giro=4), .85, 1.25), sierra1=simple("rupestre_1", "natural", 1.02, .34, cx=.52, cy=.5, z0=1.02, z1=1.16, prof=.05, dx=.10, lat=.014), sierra2=simple("rupestre_3", "natural", 1.04, .34, cx=.5, cy=.5, z0=1.14, z1=1.03, prof=.05, dx=-.08),
         restauradora=simple("restauradora_105", "calido", .98, .30, z0=1.02, z1=1.11, prof=.06), atardecer=atardecer, ahora=simple("excavacion_111", "futuro", 1.05, .32, z0=1.03, z1=1.13, prof=.06), aerea=simple("guachis_c2_above", "natural", .98, .30, cx=.50, cy=.5, z0=1.04, z1=1.16, prof=.04, dx=.06),
         antes=funde(simple("linne_053", "archivo", 1.0, .36, z0=1.05, z1=1.13, prof=.05), simple("coy78d", "archivo", 1.0, .36, cx=.70, cy=.5, z0=1.03, z1=1.10, prof=.04, dx=.05), 1.25, 1.65))
if __name__ == "__main__":
    for n in sys.argv[1:] or G: d = TM[n]["clip"]; toma(n, d, G[n](d))
