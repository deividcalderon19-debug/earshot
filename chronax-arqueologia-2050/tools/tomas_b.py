"""Clips a partir de los cuadros clave de Blender: movimiento continuo por reproyección, atmósfera, efectos y etalonaje.

  python tools/tomas_b.py teo_vuelo avion …      (SOLO=0.1,0.5,0.9 ESC=0.5 para revisar)
"""
import json, sys
from motor import *
import camara as K
TM = {x["id"]: x for x in json.loads((R / "src/data/tomas.json").read_text())}
_T = {}
def T(n):
    if n not in _T: _T[n] = K.Toma(n)
    return _T[n]
def paso(x): return .8 * x + .2 * suave(x)                                      # casi lineal: arranca y frena apenas
def ruido2d(x, y, e, sem=0):
    """ruido de valor en coordenadas del mundo"""
    n = 256; g = np.random.default_rng(sem).random((n, n)).astype(np.float32); return cv2.remap(cv2.GaussianBlur(np.pad(g, 2, mode="wrap"), (0, 0), .6), ((x / e) % n + 2).astype(np.float32), ((y / e) % n + 2).astype(np.float32), cv2.INTER_LINEAR)
def mota(img, i, n=46, sem=1, col=None, a=.5):
    r = np.random.default_rng(sem).random((n, 4)); t = i / FPS; h, w = img.shape[:2]; m = np.zeros((h, w), np.float32)
    for q in r: x = ((q[0] + .010 * t * (1 + q[2]) + .008 * math.sin(t * .8 + q[3] * 30)) % 1) * w; y = ((q[1] - .009 * t * (1 + q[3])) % 1) * h; cv2.circle(m, (int(x * 8), int(y * 8)), int((1.2 + 3.6 * q[2] ** 3) * ESC * 8), float(.25 + .75 * (.5 + .5 * math.sin(t * 1.2 + q[0] * 40))), -1, cv2.LINE_AA, 3)
    return img + cv2.GaussianBlur(m, (0, 0), 1.3 * ESC)[..., None] * (col if col is not None else L["oro_claro"]) * a
def nitidez(x8, k=.35): return np.clip(x8 + k * (x8.astype(np.float32) - cv2.GaussianBlur(x8, (0, 0), 1.2 * max(ESC, .4))), 0, 255).astype(np.uint8)
def lineas(dep):
    """aristas del modelo a partir de la profundidad: dibujo de alambre"""
    q = 1 / np.minimum(dep, 1e6); lap = np.abs(cv2.Laplacian(q.astype(np.float32), cv2.CV_32F, ksize=3)) / q; return cv2.GaussianBlur(np.clip(lap * 10 - .12, 0, 1), (0, 0), .8 * ESC)

def aire(img, dep, dens, col, desde=250., fmax=.8):
    z = np.minimum(dep, 9000.); f = np.where(dep > 9e4, 0, (1 - np.exp(-np.maximum(z - desde, 0) / dens)) * fmax)[..., None]; return img * (1 - f) + np.asarray(col, np.float32) * f

HORA = dict(manana=dict(exp=2.0, aire=(1.05, .80, .56), dens=9000, gana=(1.02, 1.0, .97)), ocaso=dict(exp=1.75, aire=(1.15, .62, .34), dens=12000, gana=(1.10, .93, .80)))
def teo(nombre, a=0., b=1., hora="manana", efecto=None, oscuro=0., mult=1.):
    def hace(dur):
        h = HORA[hora]; cielo = np.linspace(1, 0, H, dtype=np.float32)[:, None, None]
        def f(i, t):
            u = a + (b - a) * paso(t / dur); img, dep, C = T(nombre).vista("", u, H, W); img = np.minimum(img, 12) * h["exp"] * np.array(h["gana"], np.float32); img = aire(img, dep, h["dens"], h["aire"]); ci = (dep > 9e4)[..., None]; img = np.where(ci, img * (.86 + .14 * (1 - cielo)), img)
            if efecto:
                X, Y, Z = K.mundo(dep, C); bn = (img @ np.array([.25, .62, .13], np.float32)); ln = lineas(dep); e = efecto; s = rampa(t / dur, e.get("t0", .1), e.get("t1", .8))
                if e["modo"] == "altura": c = Z + 5 * (ruido2d(X, Y, 14, 2) - .5) + .02 * np.hypot(X - e["c"][0], Y - e["c"][1]); lim_ = -8 + (e["alto"] + 14) * s; bd = 1.6
                else: c = np.hypot(X - e["c"][0], Y - e["c"][1]) + 26 * (ruido2d(X, Y, 30, 2) - .5); lim_ = -40 + e["r"] * s; bd = 9.
                m = np.clip((lim_ - c) / bd + .5, 0, 1); m = np.where(ci[..., 0], s, m)
                di = np.hypot(X - e["c"][0], Y - e["c"][1]); lej0 = 700 if e["modo"] == "altura" else .80 * e["r"]; far = np.clip((di - lej0) / 250, 0, 1) * (~ci[..., 0]) * ((Y > e["c"][1]) if e["modo"] == "altura" else 1.)  # el paisaje lejano aparece con el cielo
                mf = np.clip(s * 1.5 - .25 + .5 * (ruido2d(X, Y, 160, 4) - .5), 0, 1); m = (m * (1 - far) + mf * far)[..., None]
                pz = np.maximum(dep / C[12], .02); g = np.clip(np.log2(np.maximum(pz * 3.2, .3)), -1, 4); q = 2. ** np.ceil(g); pts = ((np.abs((X / q) % 1 - .5) < .24) & (np.abs((Y / q + Z / q) % 1 - .5) < .24)).astype(np.float32); pts = cv2.GaussianBlur(pts, (0, 0), .6 * ESC); lej = np.clip(1.15 - dep / 1900, .06, 1); kk = np.clip(Z / 60, 0, 1)[..., None]
                malla = (L["azul"] * (1 - kk) + L["jade_claro"] * kk) * (pts * (.16 + 1.1 * bn) * lej + ln * 1.05 * lej)[..., None] + np.array([.004, .008, .010], np.float32) + img * .035; malla = np.where(ci, np.array([.006, .012, .015], np.float32) * (1.4 - cielo), malla)
                br = (np.exp(-((c - lim_) / (bd * 1.3)) ** 2) * (1 - far))[..., None] * (~ci) * min(1, s * 12) * min(1, (1 - s) * 10); img = malla * (1 - m) + img * m + br * L["oro_claro"] * .9
            img = brillo(img, .30, .85, 26); img = mota(img, i, a=.35) if nombre == "teo_calzada" else img; return nitidez(a8(img * (1 - oscuro) * mult, .34, .92, .92))
        return f
    return hace

def avion(dur):
    def f(i, t):
        u = paso(t / dur); base, dep, C = T("selva").vista("", u, H, W); base = np.maximum(base[..., :3] * 2.5, np.array([.040, .052, .030], np.float32)); X, Y, Z = K.mundo(dep, C); ci = (dep > 9e4)
        base = aire(base, dep, 1500, (.78, .74, .62), 260, .9); base = np.where(ci[..., None], base * np.array([.62, .66, .68], np.float32), base)
        cy = C[1] + 205 + 8 * math.sin(t * .6); x0 = C[0] + 44; ancho = 104; en = rampa(t, .35, 1.2)
        d = Y - cy; m = np.clip(-d / 5 + .5, 0, 1) * (np.abs(X - x0) < ancho) * (~ci); r_ = np.ones((max(3, round(7 * ESC)) | 1,) * 2, np.uint8); m_ = m.astype(np.float32); bd = cv2.GaussianBlur((cv2.dilate(m_, r_) - cv2.erode(m_, r_)) * np.exp(-(d / 16) ** 2).astype(np.float32) * (np.abs(X - x0) < ancho - 2), (0, 0), 1.2 * ESC); lat = np.exp(-((np.abs(X - x0) - ancho) / 1.1) ** 2) * (d < 0) * (~ci)
        k = np.clip((Z + 2) / 34, 0, 1)[..., None]; bn = np.clip(base @ np.array([.25, .62, .13], np.float32), 0, 1.4)[..., None]; q = 1.5; pts = ((np.abs((X / q) % 1 - .5) < .33) & (np.abs((Y / q) % 1 - .5) < .33)).astype(np.float32)[..., None]
        dem = (L["azul"] * .9 * (1 - k) + L["jade_claro"] * .9 * k + L["oro_claro"] * np.clip(k * 2 - 1.1, 0, 1)) * (.12 + 2.1 * bn) * (.35 + .9 * pts)
        img = base * (1 - .86 * en * m[..., None]) + dem * m[..., None] * en * .95 + (L["azul_claro"] * bd[..., None] * .85 + L["azul"] * lat[..., None] * .8) * en
        C0 = T("avion").cam(u, H, W); C0[14] -= .055 * H; im2, d2, C2 = T("avion").vista("", u, H, W, T=C0); al = np.clip(im2[..., 3:4], 0, 1); sx, sy = proy(C2, (0, .2, -1.45))
        haz = np.zeros((H, W), np.float32); pts2 = [proy(C, (x0 + s * ancho, cy, 14)) for s in np.linspace(-1, 1, 25)]; cv2.fillPoly(haz, [np.array([(sx, sy)] + pts2, np.float32).round().astype(np.int32)], 1., cv2.LINE_AA); yy = np.arange(H, dtype=np.float32)[:, None]; haz = cv2.GaussianBlur(haz, (0, 0), 2 * ESC) * np.clip(1.1 - (yy - sy) / (H * .34), .22, 1)
        r = np.random.default_rng(i); ra = np.zeros((H, W), np.float32); fase = (t * 5.5) % 2; bar = fase - 1 if fase < 1 else 1.0 - (fase - 1) * 2 if False else (1 - abs(fase - 1)) * 2 - 1
        for j in range(9): s = max(-1, min(1, bar + (j - 4) * .035)); x, y = proy(C, (x0 + s * ancho, cy + r.uniform(-1, 1), 14)); cv2.line(ra, (int(sx * 8), int(sy * 8)), (int(x * 8), int(y * 8)), 1., max(1, round(1.6 * ESC)), cv2.LINE_AA, 3); cv2.circle(ra, (int(x), int(y)), max(2, round(4 * ESC)), 2., -1, cv2.LINE_AA)
        img = img + (haz * .050 + ra * .55)[..., None] * L["azul_claro"] * en
        img = img * (1 - al) + im2[..., :3] * 1.55 * (al > .02); return nitidez(a8(brillo(img, .35, .9, 24), .34, .95, .95))
    return f
def proy(C, p):
    q = np.asarray(p, float) - C[:3]; z = max(q @ C[9:12], .1); return float(C[13] + C[12] * (q @ C[3:6]) / z), float(C[14] - C[12] * (q @ C[6:9]) / z)

def sobre(img, dep, fo):
    """compone el objeto sobre el fondo con el borde recortado un par de píxeles y suavizado"""
    a = (dep < 9e4).astype(np.float32); r = max(1, round(1.6 * ESC)); a = cv2.GaussianBlur(cv2.erode(a, np.ones((2 * r + 1,) * 2, np.uint8)), (0, 0), max(.7, 1.0 * ESC))[..., None]; return fo * (1 - a) + np.where((dep > 9e4)[..., None], fo, img) * a
def campo(img, dep, foco, k):
    """profundidad de campo aproximada con tres capas"""
    c = np.clip(np.abs(1 / np.minimum(dep, 60) - 1 / foco) * k, 0, 1); a = cv2.GaussianBlur(img, (0, 0), 3.2 * ESC); b = cv2.GaussianBlur(img, (0, 0), 9 * ESC); c = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 3 * ESC)[..., None]; x = np.clip(c * 2, 0, 1); y = np.clip(c * 2 - 1, 0, 1); return (img * (1 - x) + a * x) * (1 - y) + b * y
def fondo_lab(i, c1=(.010, .030, .034), c2=(.002, .004, .005)):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((x / W - .62) / .55) ** 2 + ((y / H - .38) / .42) ** 2))[..., None]; return np.array(c1, np.float32) * g + np.array(c2, np.float32)
def helice(nombre):
    def hace(dur):
        fo = fondo_lab(0)
        def f(i, t): u = paso(t / dur); img, dep, C = T(nombre).vista("", u, H, W); foco = float(np.linalg.norm(C[:3])) * .93; img = sobre(img * 1.25, dep, fo); img = campo(img, np.minimum(dep, 40), foco, 5.); return nitidez(a8(brillo(mota(img, i, 60, 4, L["azul_claro"], .35), .5, .7, 26), .4, .92, 1.0), .25)
        return f
    return hace
def obsidiana(dur):
    fo = fondo_lab(0, (.012, .030, .036))
    def f(i, t):
        u = paso(t / dur); img, dep, C = T("obsidiana").vista("", u, H, W); lej = np.clip((dep - 9.5) / 6, 0, 1)[..., None]; img = sobre(img * 1.55 * (1 - lej) + fo * lej, dep, fo); a, b = proy(C, (.92, -.34, 2.02)), proy(C, (.50, -.20, 1.86)); on = rampa(t, .5, .8) * (.82 + .18 * math.sin(t * 34)); m = np.zeros((H, W), np.float32); cv2.line(m, (int(a[0] * 8), int(a[1] * 8)), (int(b[0] * 8), int(b[1] * 8)), 1., max(2, round(5 * ESC)), cv2.LINE_AA, 3); g = np.zeros((H, W), np.float32); cv2.circle(g, (int(b[0]), int(b[1])), max(2, round(9 * ESC)), 1., -1, cv2.LINE_AA)
        img = img + (cv2.GaussianBlur(m, (0, 0), 2 * ESC) * 1.6 + cv2.GaussianBlur(g, (0, 0), 5 * ESC) * 3.5 + cv2.GaussianBlur(g, (0, 0), 38 * ESC) * 3.2)[..., None] * L["azul_claro"] * on; return nitidez(a8(brillo(img, .5, .75, 24), .4, .95, 1.0))
    return f
def galeria(dur):
    def f(i, t): u = paso(t / dur); img, dep, C = T("galeria").vista("", u, H, W); img = img * 1.35; img = campo(img, np.minimum(dep, 60), 7.5, 1.6); return nitidez(a8(brillo(img, .45, .8, 26), .3, .95, 1.0))
    return f
def juego(dur):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((x / W - .5) / .7) ** 2 + ((y / H - .45) / .5) ** 2))[..., None]; fo = lin("#0F2A2E") * (1 - g) + lin("#2E7F86") * g
    def f(i, t): u = paso(t / dur); img, dep, C = T("juego").vista("", u, H, W); cerca = cv2.dilate((dep > 9e4).astype(np.uint8), np.ones((round(60 * ESC) | 1,) * 2, np.uint8)) > 0; dep = np.where(cerca & (np.abs(img[..., :3] - np.array([.586, .516, .379], np.float32)).max(-1) < .035), 1e6, dep).astype(np.float32); return nitidez(a8(sobre(img * .95, dep, fo), .18, 1.02, 1.0), .25)
    return f

G = dict(teo_vuelo=teo("teo_vuelo", 0, .30), titulo=teo("teo_vuelo", .34, 1.), teo_calzada=teo("teo_calzada", efecto=dict(modo="altura", c=(0, 760), alto=95, t0=.04, t1=.78)), teo_aereo=teo("teo_sol", efecto=dict(modo="radio", c=(205, 0), r=1500, t0=.10, t1=.82)),
         teo_alta=teo("teo_alta", 0, .38, "ocaso"), cierre=teo("teo_alta", .37, 1., "ocaso", oscuro=.12), avion=avion, adn=helice("adn"), adn2=helice("adn2"), obsidiana=obsidiana, galeria=galeria, juego=juego)
if __name__ == "__main__":
    for n in sys.argv[1:] or G: d = TM[n]["clip"]; toma(n, d, G[n](d))
