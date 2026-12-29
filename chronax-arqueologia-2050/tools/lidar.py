"""Paisaje LiDAR simulado: un sitio ficticio bajo la selva, útil para explicar el método sin mostrar un lugar real.

  python tools/lidar.py pulsos | paisaje | holograma     (SOLO=0.1,0.5,0.9 ESC=0.5 para revisar)
"""
import json, sys
from motor import *
from numba import njit

LX, LY, RES = 900., 1300., 1.0                    # metros
def ruido(nx, ny, escala, oct, sem):
    """ruido de valor suavizado por octavas"""
    r = np.random.default_rng(sem); s = np.zeros((ny, nx), np.float32); a, e, tot = 1., escala, 0.
    for _ in range(oct):
        g = r.standard_normal((int(ny / e) + 4, int(nx / e) + 4)).astype(np.float32); s += a * cv2.resize(cv2.GaussianBlur(g, (0, 0), .7), (nx, ny), interpolation=cv2.INTER_CUBIC); tot += a; a *= .5; e /= 2
    return s / tot
def sitio(sem=5):
    """modelo digital de elevación: lomas, un arroyo, plataformas, pirámides, calzada, aguada y montículos domésticos"""
    nx, ny = int(LX / RES), int(LY / RES); Y, X = np.mgrid[0:ny, 0:nx].astype(np.float32) * RES; X -= LX / 2; Y -= LY / 2; z = 21 * ruido(nx, ny, 230, 5, sem) + 2.2 * ruido(nx, ny, 40, 4, sem + 1)
    nat = z.copy(); arr = np.exp(-((X + 250 + 60 * np.sin(Y / 140) + .12 * Y) / 26) ** 2); z -= 7 * arr; est = np.zeros_like(z)
    def base(x, y): return float(z[int((y + LY / 2) / RES), int((x + LX / 2) / RES)])
    def caja(x, y, a, b, h, g=0., talud=2.5, nivel=None, peso=1.):
        nonlocal z; c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); u = (X - x) * c + (Y - y) * s; v = -(X - x) * s + (Y - y) * c; d = np.minimum(a / 2 - np.abs(u), b / 2 - np.abs(v)); k = np.clip(d / talud, 0, 1); n = nivel if nivel is not None else base(x, y); z = np.where(k > 0, np.maximum(z, n + h * k), z); est[:] = np.maximum(est, k * min(1, h / 2.5) * peso)
    n0 = 9.; m = np.clip(np.minimum(190 - np.abs(X - 40), 260 - np.abs(Y - 60)) / 60, 0, 1); z = z * (1 - m * .92) + n0 * m * .92    # terreno nivelado
    G = 9
    caja(40, 92, 236, 300, 3.2, G, 7, n0, .22); caja(62, -70, 170, 130, 3.2, G, 7, n0, .22); caja(-70, 150, 70, 120, 3.2, G + 6, 6, n0, .22); n1 = n0 + 3.2
    for k in range(6): caja(40 - 24, 205, 86 - 13 * k, 86 - 13 * k, 4.2 * (k + 1), G, 3, n1)                                          # pirámide mayor
    for k in range(4): caja(40 + 92, 60, 40 - 8 * k, 118 - 14 * k, 3.1 * (k + 1), G, 2.5, n1)
    for k in range(4): caja(40 - 86, 78, 44 - 9 * k, 44 - 9 * k, 3.3 * (k + 1), G, 2.5, n1)
    for x, y, a, b, h in ((40, -30, 60, 24, 4), (74, -96, 90, 22, 5), (-30, -92, 34, 60, 4.5), (110, 150, 30, 30, 6), (-48, 150, 26, 36, 5)): caja(x, y, a, b, h, G, 2.2, n1)
    for q in (-1, 1): caja(-6 + q * 15, 12, 16, 62, 4.5, G, 3.5, n1)                                                                 # juego de pelota
    for k in range(60): t = k / 59; caja(70 + 28 * math.sin(t * 2.2) + t * 60, -150 - t * 330, 13, 9, 1.3, G, 2)                           # calzada
    n2 = base(150, -490); caja(150, -500, 150, 120, 2.6, 22, 5, n2, .22)
    for x, y, a, b, h, g in ((118, -470, 40, 40, 11, 22), (190, -515, 26, 70, 7, 22), (128, -548, 70, 20, 5, 22)):
        for k in range(3): caja(x, y, a - 9 * k, b - 9 * k, h * (k + 1) / 3, g, 2.2, n2 + 2.6)
    d = np.hypot(X - 262, (Y - 60) * .8); z -= 5.5 * np.clip((52 - d) / 14, 0, 1); z += 1.6 * np.exp(-((d - 58) / 7) ** 2)                 # aguada
    r = np.random.default_rng(sem + 9); casas = []
    for _ in range(900):
        x, y = r.uniform(-LX / 2 + 20, LX / 2 - 20), r.uniform(-LY / 2 + 20, LY / 2 - 20)
        if (abs(x - 40) < 150 and -150 < y < 270) or arr[int(y + LY / 2), int(x + LX / 2)] > .15 or np.hypot(x - 262, y - 60) < 80 or (abs(x - 150) < 100 and abs(y + 500) < 85) or base(x, y) < -5 or r.random() > .75 * math.exp(-np.hypot(x - 60, (y + 40) * .7) / 520) + .12: continue
        if any(abs(x - a) < 42 and abs(y - b) < 42 for a, b in casas): continue
        casas.append((x, y)); g = r.uniform(-20, 40); nb = base(x, y); caja(x, y, 30, 26, .9, g, 1.6, nb, .35)
        for q in range(r.integers(2, 5)): a = math.radians(g + 90 * q); caja(x + 11 * math.cos(a), y + 9 * math.sin(a), 13, 6.5, r.uniform(2, 3.4), g + 90 * q + 90, 1.4, nb)
        if len(casas) > 135: break
    m = np.clip(est * 3, 0, 1); z = z * (1 - m) + (.35 * z + .65 * cv2.GaussianBlur(z, (0, 0), 3.2)) * m; z += (.18 + .55 * m) * ruido(nx, ny, 9, 3, 77) + .8 * m * ruido(nx, ny, 26, 2, 78)   # derrumbe y raíces: los edificios llegan a hoy como montículos
    return X, Y, z.astype(np.float32), est.astype(np.float32), casas
_c = R / "cache/sitio.npz"
def carga():
    if not _c.exists():
        X, Y, z, est, casas = sitio(); _c.parent.mkdir(exist_ok=True); np.savez(_c, z=z, est=est, casas=np.array(casas))
    d = np.load(_c); return d["z"], d["est"], d["casas"]
def altura(z, x, y):
    """muestreo bilineal del modelo en coordenadas del sitio"""
    u = np.clip((np.asarray(x) + LX / 2) / RES, 0, z.shape[1] - 1.01).astype(np.float32); v = np.clip((np.asarray(y) + LY / 2) / RES, 0, z.shape[0] - 1.01).astype(np.float32); a, b = u.astype(np.int32), v.astype(np.int32); u, v = u - a, v - b
    return ((z[b, a] * (1 - u) + z[b, a + 1] * u) * (1 - v) + (z[b + 1, a] * (1 - u) + z[b + 1, a + 1] * u) * v).astype(np.float32)
def sombra(z, az=315, alt=35, k=1.6):
    gy, gx = np.gradient(z * k, RES); a, e = math.radians(az), math.radians(alt); n = 1 / np.sqrt(gx * gx + gy * gy + 1); lx, ly, lz = math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e); return np.clip((-gx * lx - gy * ly + lz) * n, 0, 1)
def ambiente(z, r=14): return np.clip(.5 + (z - cv2.GaussianBlur(z, (0, 0), r)) / 7, 0, 1)

def puntos(sem=3, paso=.62, arboles=11500):
    z, est, casas = carga(); r = np.random.default_rng(sem); gx, gy = np.meshgrid(np.arange(-LX / 2, LX / 2, paso), np.arange(-LY / 2, LY / 2, paso)); n = gx.size; x, y = (gx.ravel() + r.uniform(-.55, .55, n) * paso).astype(np.float32), (gy.ravel() + r.uniform(-.55, .55, n) * paso).astype(np.float32); h = altura(z, x, y)
    s = altura(.62 * sombra(z) + .38 * sombra(z, 60, 50), x, y); ao = altura(ambiente(z), x, y); e = altura(est, x, y)
    k = np.clip((h + 4) / 40, 0, 1)[:, None]; base = L["tierra"] * .34 * (1 - k) + (L["tierra"] * .5 + L["oro"] * .32) * k + L["azul"] * np.clip((2 - h) / 12, 0, 1)[:, None] * .12
    col = base * (.05 + 1.5 * s ** 1.6)[:, None] * (.25 + 1.0 * ao)[:, None] + L["oro"] * (e * (.02 + .62 * s ** 2.2) * (.35 + .9 * ao))[:, None]; col *= r.uniform(.82, 1.15, n).astype(np.float32)[:, None]
    suelo = np.stack([x, y, h + r.normal(0, .05, n).astype(np.float32)], 1).astype(np.float32); csuelo = col.astype(np.float32)
    ax, ay = r.uniform(-LX / 2, LX / 2, arboles).astype(np.float32), r.uniform(-LY / 2, LY / 2, arboles).astype(np.float32); ah = altura(z, ax, ay); alto = np.clip(r.normal(15, 3.6, arboles), 7, 27).astype(np.float32); rad = np.clip(r.normal(4.6, 1.1, arboles), 2.4, 7.5).astype(np.float32); tono = r.uniform(.6, 1.25, arboles).astype(np.float32)
    m = 330; T = np.repeat(np.arange(arboles), m); N = len(T); u, v = r.uniform(0, 2 * math.pi, N), r.uniform(-.35, 1, N); q = np.sqrt(np.maximum(0, 1 - v * v)) * r.uniform(.55, 1, N) ** .5; lob = 1 + .22 * np.sin(u * 3 + T) + .16 * np.sin(u * 5 + T * 1.7)
    px = ax[T] + rad[T] * q * lob * np.cos(u); py = ay[T] + rad[T] * q * lob * np.sin(u); copa = alto[T] * .3; pz = ah[T] + alto[T] * .72 + copa * v * r.uniform(.8, 1.05, N)
    tr = r.random(N) < .07; px = np.where(tr, ax[T] + r.normal(0, .18, N), px); py = np.where(tr, ay[T] + r.normal(0, .18, N), py); pz = np.where(tr, ah[T] + alto[T] * .72 * r.random(N), pz); kk = np.clip((v + .35) / 1.35, 0, 1) ** 1.5
    c = (L["jade"][None] * (.10 + .75 * kk[:, None]) + L["jade_claro"][None] * (.28 * kk[:, None] ** 3)) * tono[T][:, None]; c[tr] = L["tierra"] * .35; veg = np.stack([px, py, pz], 1).astype(np.float32)
    return dict(suelo=suelo, csuelo=csuelo, veg=veg, cveg=c.astype(np.float32), T=T.astype(np.int32), ax=ax, ay=ay, alto=alto, ah=ah, rnd=r.random(N).astype(np.float32), est=e.astype(np.float32), z=z, casas=casas)

def trazo(img, cam, a, b, col, grosor=1.6, zb=None):
    """segmento luminoso en el espacio, sumado a la imagen; con zb se oculta detrás de los puntos"""
    u0, v0, d0 = cam(a); u1, v1, d1 = cam(b)
    if d0 < 1 or d1 < 1: return
    if zb is None: cv2.line(img, (int(u0 * 8), int(v0 * 8)), (int(u1 * 8), int(v1 * 8)), tuple(float(v) for v in col), max(1, round(grosor * ESC)), cv2.LINE_AA, 3); return
    m = np.zeros(img.shape[:2], np.float32); cv2.line(m, (int(u0 * 8), int(v0 * 8)), (int(u1 * 8), int(v1 * 8)), 1., max(1, round(grosor * ESC)), cv2.LINE_AA, 3)
    if zb is not None: m *= zb > min(d0, d1) * .98
    img += m[..., None] * col

D = None
def fondo(cam):
    y = np.linspace(0, 1, cam.h, dtype=np.float32)[:, None, None]; return np.repeat(np.array([.0035, .0065, .0075], np.float32) * (1 - y) + np.array([.0015, .0022, .0026], np.float32) * y, cam.w, 1).copy()

def pulsos(dur):
    """corte de la selva: los pulsos bajan, unos rebotan en las hojas y otros llegan al suelo; después se retira la vegetación"""
    r = np.random.default_rng(1); K = 760; ry = r.uniform(-190, 210, K); rx = r.uniform(-4, 34, K); t0 = np.sort(r.uniform(.05, 3.0, K)); hs = altura(D["z"], (rx + 40).astype(np.float32), ry.astype(np.float32)); hoja = r.random(K) < .55; hr = np.where(hoja, hs + r.uniform(9, 17, K), hs)
    def f(i, t):
        u = t / dur; q = suave2((u - .36) / .64); ojo = interp([(-150, -60, 26), (-168, -76, 44), (-230, -250, 170), (-190, -330, 285)], q); mira = interp([(40, 6, 29), (40, 14, 27), (40, 60, 6), (40, 62, -30)], q); cam = Camara(ojo, mira, 46 + 4 * q)
        quita = rampa(u, .40, .78); frente = -LX / 2 + (LX + 260) * quita; img = fondo(cam); zb = np.full((cam.h, cam.w), 1e9, np.float32); nube(cam, D["suelo"], D["csuelo"] * (.35 + .85 * rampa(u, .30, .74)), .88, img=img, zb=zb, rmax=56)
        v = D["veg"]; s = np.maximum(0, (frente - v[:, 0] + D["rnd"] * 120)) / 130; vis = (s < 1) & (v[:, 0] > (8 - 400 * rampa(u, .30, .5)) - 0); p = v[vis].copy(); k = s[vis]; p[:, 2] += (k * k * 46).astype(np.float32); c = D["cveg"][vis] * (1.25 * (1 - k) ** 1.4)[:, None].astype(np.float32); nube(cam, p, c, .42, img=img, zb=zb); img, zb = cierra(img, zb); img = edl(img, zb, 46)
        apaga = 1 - rampa(u, .40, .52)
        if apaga > 0:
            cap = np.zeros_like(img)
            for j in range(K):
                a = t - t0[j]
                if a < 0 or a > 1.1: continue
                cae = lim(a / .30); X0 = rx[j] + 2; z1 = 60 - (60 - hr[j]) * cae
                if cae < 1: trazo(cap, cam, (X0, ry[j], min(62, z1 + 13)), (X0, ry[j], z1), L["azul_claro"] * 2.4 * apaga, 3.4)
                else:
                    e = 1 - lim((a - .30) / .8); trazo(cap, cam, (X0, ry[j], 62), (X0, ry[j], hr[j]), L["azul"] * .20 * e * apaga, 1.6); x, y, d = cam((X0, ry[j], hr[j])); c = tuple(float(v) for v in ((L["jade_claro"] if hoja[j] else L["oro_claro"] * 1.5) * 1.6 * e * apaga))
                    if d > 2: cv2.circle(cap, (int(x * 8), int(y * 8)), int((4 + 13 * (1 - e)) * ESC * 8), c, -1 if e > .8 else max(1, round(2.4 * ESC)), cv2.LINE_AA, 3)
            img = img + cap
        return a8(brillo(img * 1.55, .5, .55), .3, 1.05)
    return f

def paisaje(dur):
    """vuelo sobre el terreno ya despejado: así se vería un paisaje completo"""
    def f(i, t):
        u = suave(t / dur) * .75 + t / dur * .25; ojo = interp([(170, -640, 95), (110, -470, 130), (-10, -300, 210), (-120, -260, 330)], u); mira = interp([(120, -420, 0), (70, -170, 0), (40, 60, 6), (40, 110, 0)], u); cam = Camara(ojo, mira, 50); img = fondo(cam); zb = np.full((cam.h, cam.w), 1e9, np.float32); on = 60 + 1500 * suave(t / dur * 1.15); o = np.hypot(D["suelo"][:, 0] - 150, D["suelo"][:, 1] + 520)
        k = np.clip((on - o) / 90, 0, 1); borde = np.exp(-((o - on) / 14) ** 2); c = D["csuelo"] * (.30 + .85 * k)[:, None] + (L["azul_claro"][None] * (borde * .5)[:, None] + L["jade_claro"][None] * (D["est"] * k * .05)[:, None]).astype(np.float32); nube(cam, D["suelo"], c.astype(np.float32), .78, img=img, zb=zb, rmax=26); img, zb = cierra(img, zb); img = edl(img, zb, 46)
        niebla = np.clip((zb - 380) / 900, 0, .82)[..., None]; img = img * (1 - niebla) + np.array([.006, .013, .016], np.float32) * niebla; return a8(brillo(img * 1.55, .5, .55), .3, 1.05)
    return f

def lum(c): return c @ np.array([.25, .62, .13], np.float32)
def holograma(dur):
    """la selva se abre y deja ver el terreno: vista alta y breve"""
    def f(i, t):
        u = t / dur; ojo = interp([(-250, -520, 330), (-150, -420, 300), (-60, -330, 280)], u); cam = Camara(ojo, (40, 60, 0), 46); img = fondo(cam); zb = np.full((cam.h, cam.w), 1e9, np.float32); ab = 620 * suave2((t - .15) / (dur - .55)); nube(cam, D["suelo"], D["csuelo"], .78, img=img, zb=zb, rmax=26); v = D["veg"]; ro = np.hypot(v[:, 0] - 40, v[:, 1] - 60) + 40 * D["rnd"]; k = np.clip((ab - ro) / 70, 0, 1); q = k < 1; p = v[q].copy(); p[:, 2] += k[q] ** 2 * 60; bd = (k[q] > 0)[:, None]; c = D["cveg"][q] * (1 - .5 * k[q])[:, None] + bd * L["azul_claro"] * .35 * (1 - k[q])[:, None]; nube(cam, p, c.astype(np.float32), .62, img=img, zb=zb); img, zb = cierra(img, zb); img = edl(img, zb, 46); return a8(brillo(img * 1.55, .5, .55), .3, 1.05)
    return f

def red_neuronal(dur):
    """una red sobre el relieve: los nodos son montículos del modelo ficticio"""
    r = np.random.default_rng(4); cs = np.array([(x, y) for x, y in D["casas"] if abs(x) < 380]); ex = np.array([(16, 205), (132, 60), (-46, 78), (40, -30), (74, -96), (-30, -92), (150, 150), (-48, 150), (150, -480), (190, -515)]); N = np.vstack([ex, cs[r.permutation(len(cs))[:70]]]).astype(np.float32); z = altura(D["z"], N[:, 0], N[:, 1]); P = np.column_stack([N, z + 26 + r.uniform(0, 16, len(N))]); d = np.linalg.norm(N[:, None] - N[None], axis=2); A = {tuple(sorted((a, int(b)))) for a in range(len(N)) for b in np.argsort(d[a])[1:4]}; A = [e for e in A if d[e] < 230]; na = np.hypot(N[:, 0] - 40, N[:, 1] + 300) / 260 - .5
    base = lum(D["csuelo"])[:, None]; k = np.clip((D["suelo"][:, 2:3] + 4) / 40, 0, 1); col = ((L["azul"] * (1 - k) + L["jade_claro"] * k) * base * 2.3).astype(np.float32)
    def f(i, t):
        u = t / dur; ojo = interp([(-120, -640, 120), (-30, -520, 150), (60, -400, 190)], u); cam = Camara(ojo, (50, 20, 10), 50); img = fondo(cam); zb = np.full((cam.h, cam.w), 1e9, np.float32); nube(cam, D["suelo"], col, .78, img=img, zb=zb, rmax=26); img, zb = cierra(img, zb); img = edl(img, zb, 46); nb = np.clip((zb - 380) / 900, 0, .86)[..., None]; img = img * (1 - nb) + np.array([.004, .010, .013], np.float32) * nb; cap = np.zeros_like(img)
        for j, p in enumerate(P):
            on = rampa(t, na[j], na[j] + .5)
            if on <= 0: continue
            x, y, dd = cam(p); x2, y2, _ = cam((p[0], p[1], z[j]))
            if dd < 5: continue
            cv2.line(cap, (int(x2 * 8), int(y2 * 8)), (int(x * 8), int(y * 8)), tuple(float(v) for v in L["azul"] * .5 * on), max(1, round(1.2 * ESC)), cv2.LINE_AA, 3); cv2.circle(cap, (int(x * 8), int(y * 8)), int(min(15, 3600 / dd) * ESC * on * 8), tuple(float(v) for v in L["jade_claro"] * 1.6), -1, cv2.LINE_AA, 3)
        for q, (a, b) in enumerate(A):
            t0 = max(na[a], na[b]) + .2; on = rampa(t, t0, t0 + .6)
            if on <= 0: continue
            e = P[a] + (P[b] - P[a]) * on; trazo_c(cap, cam, P[a], e, L["azul_claro"] * .7, 2.); s = ((t - t0) * .55 + q * .37) % 1.6
            if on >= 1 and s < 1:
                x, y, dd = cam(P[a] + (P[b] - P[a]) * s)
                if dd > 5: cv2.circle(cap, (int(x * 8), int(y * 8)), int(4.6 * ESC * 8), tuple(float(v) for v in L["oro_claro"] * 2.2), -1, cv2.LINE_AA, 3)
        return a8(brillo(img * 1.4 + cap, .6, .5), .32, 1.05)
    return f
def trazo_c(cap, cam, a, b, col, g):
    u0, v0, d0 = cam(a); u1, v1, d1 = cam(b)
    if d0 > 2 and d1 > 2: cv2.line(cap, (int(u0 * 8), int(v0 * 8)), (int(u1 * 8), int(v1 * 8)), tuple(float(v) for v in col), max(1, round(g * ESC)), cv2.LINE_AA, 3)

from PIL import Image, ImageDraw, ImageFont
def fuente(t, n="IBMPlexMono-Medium.ttf"): return ImageFont.truetype(str(R / "public/fonts" / n), max(6, round(t * ESC)))
def detecta(dur):
    """detección simulada: cajas con un puntaje sobre el modelo ficticio; dos de ellas son relieve natural"""
    r = np.random.default_rng(6); G = [(16, 205, 98, "0.97"), (132, 60, 118, "0.94"), (-46, 78, 56, "0.95"), (2, 12, 72, "0.92"), (74, -96, 92, "0.90"), (40, -30, 62, "0.88"), (116, 150, 44, "0.86"), (-52, 150, 44, "0.83"), (-30, -92, 58, "0.89")]
    for x, y in D["casas"]:
        if abs(x) < 330 and -420 < y < 420: G.append((x, y, 46, f"{r.uniform(.62, .9):.2f}"))
    G += [(-262, 128, 64, "0.41"), (236, -196, 70, "0.38")]; base = lum(D["csuelo"])[:, None]; k = np.clip((D["suelo"][:, 2:3] + 4) / 40, 0, 1); gris = (D["csuelo"] * .75 + base * .35).astype(np.float32); fa = fuente(30)
    def f(i, t):
        u = suave(t / dur) * .6 + .4 * t / dur; cx, cy = 30 - 20 * u, -170 + 250 * u; cam = Camara((cx - 10, cy - 150, 760 - 170 * u), (cx, cy, 0), 47); img = fondo(cam); zb = np.full((cam.h, cam.w), 1e9, np.float32); y1 = -560 + 1250 * lim((t - .35) / 4.6); s = D["suelo"]; ba = np.exp(-((s[:, 1] - y1) / 6.) ** 2)[:, None] + .28 * np.exp(-np.maximum(y1 - s[:, 1], 0) / 40)[:, None] * (s[:, 1] < y1)[:, None]; nube(cam, s, (gris + L["azul_claro"] * ba * .55).astype(np.float32), .80, img=img, zb=zb, rmax=26); img, zb = cierra(img, zb); img = edl(img, zb, 40); y8 = a8(brillo(img * 1.5, .4, .6), .30, 1.0); im = Image.fromarray(y8); d = ImageDraw.Draw(im, "RGBA")
        for j, (x, y, l, p) in enumerate(G):
            on = rampa(t, .35 + (y + 560) / 1250 * 4.6 + .05, .35 + (y + 560) / 1250 * 4.6 + .4)
            if on <= 0: continue
            h = float(altura(D["z"], np.float32([x]), np.float32([y]))[0]); a = [cam((x + q * l / 2, y + w * l / 2, h))[:2] for q, w in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; X0, X1 = min(q[0] for q in a), max(q[0] for q in a); Y0, Y1 = min(q[1] for q in a), max(q[1] for q in a); g = 1 + .5 * (1 - on); mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2; X0, X1, Y0, Y1 = mx + (X0 - mx) * g, mx + (X1 - mx) * g, my + (Y0 - my) * g, my + (Y1 - my) * g; ok = float(p) > .5; c = (127, 224, 188) if ok else (226, 126, 98); al = int(255 * on); w = max(1, round(3 * ESC)); e = (X1 - X0) * .28
            d.rectangle((X0, Y0, X1, Y1), fill=c + (int(26 * on),))
            for (px, py, sx, sy) in ((X0, Y0, 1, 1), (X1, Y0, -1, 1), (X0, Y1, 1, -1), (X1, Y1, -1, -1)): d.line((px, py, px + sx * e, py), fill=c + (al,), width=w); d.line((px, py, px, py + sy * e), fill=c + (al,), width=w)
            if j < 9 or not ok or j % 3 == 0:
                tx = p if ok else p + " ¿relieve natural?"; b = d.textbbox((0, 0), tx, font=fa); q = 5 * ESC; ty = Y0 - (b[3] - b[1]) - 4 * q; d.rectangle((X0, ty, X0 + b[2] + 2 * q, Y0 - q), fill=(7, 9, 10, int(200 * on))); d.text((X0 + q, ty + q - b[1]), tx, font=fa, fill=c + (al,))
        return np.asarray(im)
    return f

def malla(nx, ny, partes, sem=3, res=.5, amp=1.2):
    """relieve pequeño a partir de una lista de cuerpos (x, y, ancho, largo, alto, giro)"""
    Y, X = np.mgrid[0:ny, 0:nx].astype(np.float32) * res; X -= nx * res / 2; Y -= ny * res / 2; z = 5 * ruido(nx, ny, 170, 4, sem); m = np.exp(-((np.hypot(X, Y * .8) / 135) ** 4)); z = z * (1 - m) + 1.5 * m; est = np.zeros_like(z)
    for x, y, a, b, h, g, z0 in partes:
        c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); u, v = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c; k = np.clip(np.minimum(a / 2 - np.abs(u), b / 2 - np.abs(v)) / 2.4, 0, 1); z = np.where(k > 0, np.maximum(z, z0 + h * k), z); est = np.maximum(est, k)
    s = cv2.GaussianBlur(z, (0, 0), 2.4); z = np.where(est > .01, .45 * z + .55 * s, z); z += amp * .22 * ruido(nx, ny, 14, 3, 9); return X, Y, z.astype(np.float32), est
def pinta(X, Y, z, est, sem=1):
    r = np.random.default_rng(sem); n = X.size; s = .62 * sombra(z * 2, k=1.) + .38 * sombra(z * 2, 60, 50, 1.); ao = np.clip(.5 + (z - cv2.GaussianBlur(z, (0, 0), 24)) / 8, 0, 1); c = (L["tierra"] * .34 + L["azul"] * .05) * (.06 + 1.5 * s ** 1.6)[..., None] * (.25 + ao)[..., None] + L["oro"] * (est * (.03 + .8 * s ** 2) * (.35 + .9 * ao))[..., None]; P = np.stack([X + r.uniform(-.2, .2, X.shape), Y + r.uniform(-.2, .2, X.shape), z], -1).reshape(-1, 3).astype(np.float32); return P, (c.reshape(-1, 3) * r.uniform(.82, 1.15, n)[:, None]).astype(np.float32)
def ocomtun(dur):
    """esquema: acrópolis de 80 m por lado y 10 m de alto, pirámide a 25 m, tres plazas y juego de pelota (Boletín INAH 384)"""
    g = 8; B = [(0, 0, 250, 210, 2.2, g, 1.5)] + [(-52, 18, 82 - 2 * k, 82 - 2 * k, 2.5 * (k + 1), g, 3.7) for k in range(4)] + [(-52, 34, 40 - 7 * k, 40 - 7 * k, 3 * (k + 1), g, 13.7) for k in range(5)] + [(62, 62, 46 - 8 * k, 34 - 7 * k, 4 * (k + 1), g, 3.7) for k in range(4)] + [(78, -20, 30 - 6 * k, 66 - 8 * k, 3.2 * (k + 1), g, 3.7) for k in range(3)] + [(q, -58, 15, 50, 5, g, 3.7) for q in (8, 34)] + [(-70, -76, 54, 16, 4.5, g, 3.7), (-100, -60, 16, 44, 4, g, 3.7), (20, 78, 40, 16, 4.6, g, 3.7), (14, 22, 14, 14, 2, g, 3.7)]
    P, c = pinta(*malla(760, 760, B)); fr = np.hypot(P[:, 0] + 40, P[:, 1] + 90)
    def f(i, t):
        u = t / dur; a = math.radians(-118 + 20 * u); cam = Camara((330 * math.cos(a), 330 * math.sin(a), 225 - 25 * u), (-6, -34, -6), 44); on = 20 + 420 * suave2((t + .1) / 1.3); k = np.clip((on - fr) / 40, 0, 1)[:, None]; bd = np.exp(-((fr - on) / 9) ** 2)[:, None]; img = fondo(cam); zb = np.full((cam.h, cam.w), 1e9, np.float32); q = P.copy(); q[:, 2] = P[:, 2] * k[:, 0]; nube(cam, q, (c * (.18 + .82 * k) + L["jade_claro"] * bd * .5).astype(np.float32), .80, img=img, zb=zb, rmax=26); img, zb = cierra(img, zb); img = edl(img, zb, 46); return a8(brillo(img * 1.9, .5, .55), .32, 1.05)
    return f
def saqueo(dur):
    """comparación simulada entre dos vuelos: las zanjas de saqueo aparecen como pérdida de relieve"""
    B = [(0, 0, 190, 170, 2.2, 6, 1.5)] + [(-6, 26, 78 - 11 * k, 74 - 11 * k, 3.6 * (k + 1), 6, 3.7) for k in range(6)] + [(62, -34, 28 - 6 * k, 62 - 9 * k, 3 * (k + 1), 6, 3.7) for k in range(3)] + [(-62, -30, 26 - 6 * k, 56 - 9 * k, 3 * (k + 1), 6, 3.7) for k in range(3)] + [(0, -62, 60, 16, 4, 6, 3.7)]
    X, Y, z, est = malla(620, 620, B, 5); H_ = [(-10, -4, 5.5, 20, 8, 1.5), (20, 34, 14, 5, 7, 1.9), (62, -40, 5, 18, 5.5, 2.3), (-60, -22, 15, 5, 5.5, 2.6), (6, -62, 6, 6, 4, 2.9), (-34, 48, 6, 13, 6, 3.1), (36, -8, 7, 7, 3, 3.3)]; P0, c0 = pinta(X, Y, z, est); hue = []; z2 = z.copy(); ru = .75 + .5 * ruido(620, 620, 8, 3, 21)
    for x, y, a, b, h, t0 in H_: g = np.exp(-(((X - x) / a) ** 2 + ((Y - y) / b) ** 2) ** 2) * ru; hue.append((g, h, t0)); z2 -= 0
    zf = z - sum(g * h for g, h, _ in hue); mont = sum(np.exp(-(((X - x - a * 1.9) / (a * 1.1)) ** 2 + ((Y - y + b * .4) / (b * .9)) ** 2)) * 1.6 for x, y, a, b, h, _ in H_); zf = (zf + mont * est).astype(np.float32); P1, c1 = pinta(X, Y, zf, est); dif = np.clip((z - zf) / 3, 0, 1).ravel(); K = np.zeros(X.size, np.float32)
    def f(i, t):
        u = t / dur; a = math.radians(-104 + 26 * u); cam = Camara((225 * math.cos(a), 225 * math.sin(a), 178 - 22 * u), (0, 4, 4), 46); m = np.zeros(X.size, np.float32)
        for g, h, t0 in hue: m = np.maximum(m, np.clip(g.ravel() * 6, 0, 1) * rampa(t, t0 - .8, t0 - .1))
        m = np.maximum(m, np.clip(mont.ravel() * 3, 0, 1) * rampa(t, 1.2, 2.6)); mm = m[:, None]; P = P0.copy(); P[:, 2] = P0[:, 2] * (1 - m) + P1[:, 2] * m; c = c0 * (1 - mm) + c1 * mm; al = (dif * m)[:, None]; c = c * (1 - .75 * al) + lin("#E2603C") * al * (.55 + .25 * math.sin(t * 5)); img = fondo(cam); zb = np.full((cam.h, cam.w), 1e9, np.float32); nube(cam, P, c.astype(np.float32), .92, img=img, zb=zb, rmax=26); img, zb = cierra(img, zb); img = edl(img, zb, 46); return a8(brillo(img * 1.9, .5, .6), .34, 1.05)
    return f

def greca(X, Y):
    """greca escalonada, trazo propio a partir del motivo geométrico común en Oaxaca"""
    G = ["1111111111110", "1000000000010", "1011111111010", "1010000001010", "1010111101010", "1010100101010", "1010101101010", "1010100001010", "1010111111010", "1010000000010", "1011111111110", "1000000000000"]; A = np.array([[int(c) for c in l] for l in G], np.float32); n, m = A.shape; i, j = np.floor(Y).astype(int) % n, np.floor(X).astype(int) % m; return A[i, j]
def erosion(dur):
    """relieve de piedra que pierde detalle con el paso del agua y el viento"""
    w, h = W + 120, H + 200; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / ESC; T = 1.; X, Y = xx / 78., yy / 78.; fila = np.floor(Y / 13); g = greca(X + fila * 6, Y - fila * 13) * ((Y % 13) < 12); junta = np.minimum(np.abs((Y % 13) - 12.5) < .10, 1).astype(np.float32); g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 2.2 * ESC); r1 = ruido(w, h, 240 * ESC, 6, 3); r2 = ruido(w, h, 34 * ESC, 5, 5); r3 = ruido(w, h, 7 * ESC, 3, 8); cae = cv2.GaussianBlur(ruido(w, h, 190 * ESC, 5, 12), (0, 0), 2 * ESC); cae = (cae - cae.min()) / (cae.max() - cae.min()); tono_ = np.stack([.60 + .07 * r1, .40 + .05 * r1, .255 + .03 * r1], -1)
    def f(i, t):
        u = t / dur; q = suave((t - .5) / (dur - 1.0)); e = np.clip((q * .92 - cae) / .20, 0, 1); al = g * (1 - .93 * e) * (1 - .35 * q); s = 5 + 0 * q; z = (al * 17 + r2 * (3.0 + 5 * e) + r3 * (1.2 + 1.4 * e) - 9 * e * (.6 + .5 * r1) - 7 * junta * (1 - .6 * e)) * ESC; gy, gx = np.gradient(cv2.GaussianBlur(z, (0, 0), .7 * ESC + .2 + 2.2 * q * ESC)); n = 1 / np.sqrt(gx * gx + gy * gy + 1); a = math.radians(-32 + 60 * u); lx, ly, lz = -math.cos(a) * .80, -.42, .46; dif = np.clip((-gx * lx * -1 * -1 + -gy * ly + lz) * n, 0, 1); b = cv2.GaussianBlur(z, (0, 0), 9 * ESC); ao = np.clip(.72 + (z - b) / (15 * ESC), .25, 1.15); c = tono_ * (.10 + 1.45 * dif)[..., None] * ao[..., None]; c = c * (1 - .10 * e[..., None]) + np.array([.045, .035, .03], np.float32) * (e * dif)[..., None]
        z0 = 1.0 + .06 * u; ox, oy = 60 * ESC, (150 - 70 * u) * ESC; M = np.float32([[1 / z0, 0, ox + W / 2 * (1 - 1 / z0)], [0, 1 / z0, oy + H / 2 * (1 - 1 / z0)]]); im = cv2.warpAffine(c.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); po = np.random.default_rng(5).random((90, 5)); m = np.zeros((H, W), np.float32)
        for p in po: x = ((p[0] + t * (.10 + .22 * p[2])) % 1.1 - .05) * W; y = ((p[1] + .05 * math.sin(t * 1.4 + p[3] * 9) + .02 * t) % 1) * H; cv2.ellipse(m, (int(x), int(y)), (max(1, int((3 + 16 * p[2]) * ESC)), max(1, int((1 + 1.6 * p[4]) * ESC))), 6, 0, 360, float(.15 + .5 * p[3]), -1, cv2.LINE_AA)
        im = im + cv2.GaussianBlur(m, (0, 0), 2.2 * ESC)[..., None] * np.array([.55, .43, .30], np.float32) * .5 * rampa(t, .2, 1.2); return a8(im ** 1.35 * 1.5, .42, .95)
    return f

def dur(nombre): return next(x["clip"] for x in json.loads((R / "src/data/tomas.json").read_text()) if x["id"] == nombre)
if __name__ == "__main__":
    D = puntos(); D["est"] = D["est"]
    for n in sys.argv[1:] or ("holograma", "pulsos", "ocomtun", "paisaje", "trazo", "detecta", "erosion", "saqueo"): s = dur(n); toma(n, s, (red_neuronal if n == "trazo" else globals()[n])(s))
