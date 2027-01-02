"""Montaje del reel: compone cada cuadro (3D, fotografía, rótulos, subtítulos) y lo codifica con FFmpeg.

  python scripts/montaje.py                    reel completo -> entregables/ (el nombre final se reserva para la voz de Azure)
  python scripts/montaje.py --hoja 1.5,8,24    hoja de contacto con esos segundos (revisión)
"""
import argparse, json, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Process
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafica as G
from grafica import AMBAR, CREMA, BARRO, VERDE, W, H, suave, sale, visible
from interpola import cuadro
from plan import FPS, FIN, N, TI, R, a_ref, posicion
import geometria as E3

cv2.setNumThreads(1); PAL, SUBS = TI["palabras"], TI["subs"]
FINAL = TI["motor"] == "azure"; SALIDA = "guachimontones_chronax.mp4" if FINAL else "guachimontones_chronax_BORRADOR_voz_edge.mp4"
mz = lambda a, b, u: a + (b - a) * u
luma = lambda im: (im @ np.float32([.114, .587, .299]))[..., None]
_g = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

# ---------- fotografías (solo encuadre, escala y color; sin deformar) ----------
FOTOS = dict(loma="circulo2_desde_la_loma", pano="circulo2_panoramica", iguana="guachimontones018_la_iguana", pelota="juego_de_pelota1_panoramica", pieza=None)
COLOR = dict(loma=(.04, 1.02, 1.16, 1.06, -.05), pano=(.05, .98, 1.10, 1.0, -.03), iguana=(.05, .92, 1.02, 1.02, -.02), pelota=(.04, .98, 1.08, .92, -.02), pieza=(.01, 1.10, 1.06, 1.0, 0))    # temperatura, saturación, contraste, gamma, nivel


@lru_cache(8)
def carga(k):
    if k == "pieza": im = cv2.imread(str(R / "render" / "capas" / "pieza.png"))
    else: f = R / "fotografias" / f"{FOTOS[k]}.jpg"; im = cv2.imread(str(f if f.exists() else next((R / "fotografias").glob(FOTOS[k] + "_*.jpg"))))
    im = im.astype(np.float32) / 255; t, s, c, g, b = COLOR[k]; im = np.clip(im, 0, 1) ** g; im[..., 2] *= 1 + t; im[..., 0] *= 1 - t; l = luma(im); im = l + (im - l) * s; return np.clip((im - .45) * c + .45 + b, 0, 1).astype(np.float32)


@lru_cache(12)
def _red(k, f): return cv2.resize(carga(k), None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA)


def foto(k, cx, cy, esc, ox=W / 2, oy=H / 2, ancho=W, alto=H):
    """Punto (cx, cy) de la foto (fracciones) en la posición (ox, oy) de pantalla; esc: píxeles de pantalla por alto de foto, en fracción de alto."""
    im = carga(k); h, w = im.shape[:2]; e = h / (esc * H)             # píxeles de foto por píxel de pantalla
    f = 1
    while e / f > 1.45 and f < 8: f *= 2 if e / f > 2.6 else 1.5
    src = _red(k, f) if f > 1 else im; kx, ky = src.shape[1] / w, src.shape[0] / h; M = np.float32([[e * kx, 0, (cx * w - ox * e) * kx], [0, e * ky, (cy * h - oy * e) * ky]])
    o = cv2.warpAffine(src, M, (ancho, alto), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    if e < .8: b = cv2.GaussianBlur(o, (0, 0), 1.7); o = o + (o - b) * .55                    # enfoque leve cuando hay ampliación
    return np.clip(o, 0, 1)


def va(a, b, x, y, t, s=.45):
    """Recorrido de encuadre: mezcla de avance lineal y suave."""
    u = min(max((t - a) / (b - a), 0), 1); u = u * (1 - s) + s * suave(u); return [p + (q - p) * u for p, q in zip(x, y)]


# Encuadres de la pieza: (x, y del lienzo, escala). El lienzo mide 3432 x 4856 px
PZ_W, PZ_H = 3432, 4856
def pieza(x, y, s, oy=770.0): return foto("pieza", x / PZ_W, y / PZ_H, s * PZ_H / H, W / 2, oy)
PERFIL0, PERFIL1 = (1800, 1185, 1.33), (1806, 1190, 1.45)           # encuadre de apertura; el cierre termina donde este empieza


def penumbra(im, y0, y1, op=1.0):
    """Sombra que oculta lo que queda debajo del cuerpo de la figura."""
    y = np.arange(H, dtype=np.float32); k = np.clip((y - y0) / (y1 - y0), 0, 1); k = k * k * (3 - 2 * k); im *= (1 - .985 * k * op)[:, None, None]; im += (np.float32([.020, .025, .031]) * (k * op)[:, None])[:, None, :]; return im


# ---------- planos ----------
# (inicio, fin, fundido de entrada, función). Tiempos de referencia. Fundido negativo: paso breve a negro, para no encimar la pieza de Nayarit con el sitio
def p_apertura(t): x, y, s = va(0, 1.24, PERFIL0, PERFIL1, t, 0); return penumbra(pieza(x, y, s), 985, 1120)
PANO_CX, PANO_CY = .4886, .403                                        # cima del altar en la panorámica
LOMA_CX, LOMA_CY = .5006, .418                                        # cima del altar en la foto desde la loma
def p_cima(t): u = va(1.2, 3.7, (1.30,), (1.16,), t); return foto("loma", LOMA_CX, LOMA_CY, u[0], W / 2, 770)
def p_perfil2(t): x, y, s = va(3.5, 7.1, (1890, 1130, 1.52), (1850, 1140, 1.42), t); return penumbra(pieza(x, y, s, 700), 700 + (1385 - y) * s - 20, 700 + (1385 - y) * s + 100)
def p_loma(t): c = va(12.7, 18.0, (.520, .33, 1.22), (.497, .44, 1.00), t); return foto("loma", c[0], .5 + (c[1] - .5) * (1 - 1 / c[2]) * 2, c[2])
def p_iguana(t):
    cx = 359 / 1920; e = mz(1.045, 1.0, suave((t - 17.8) / 1.5)); return foto("iguana", cx - (e - 1) * .03, .5, e)
def p_3d(k):
    def f(t): return grada(cuadro(k, posicion(k, t), True).copy(), k)
    return f
def grada(im, k):
    l = luma(im)
    if k.startswith("mapa"): return np.clip((l + (im - l) * 1.08 - .42) * 1.10 + .43, 0, 1)
    c = np.clip((im[..., 0] - im[..., 2] - .02) * 7, 0, 1) * np.clip((l[..., 0] - .40) * 5, 0, 1); c = cv2.GaussianBlur(c, (0, 0), 3)[..., None]      # cielo: más limpio y profundo
    im = im * (1 - c) + (l * .86 + (im - l) * 1.9) * np.float32([1.03, .99, .93]) * c
    n = cv2.resize(cv2.GaussianBlur(cv2.resize(c, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H)); n = (np.clip(n * 2.4 - .35, 0, 1) * (1 - c[..., 0]) * np.clip((luma(im)[..., 0] - .34) * 5, 0, 1))[..., None]      # nubes: neutras y claras
    l = luma(im); im = im * (1 - n) + np.clip(l * 1.16 + .03 + (im - l) * .2, 0, 1) * n
    q = np.clip((im[..., 2] - im[..., 1] * 1.22) * 6, 0, 1)[..., None]; l = luma(im); im = im * (1 - q) + (l + (im - l) * .62) * np.float32([1.06, .97, .97]) * q                       # tierra: de naranja a barro
    v = np.clip((im[..., 1] - im[..., 0] * 1.25) * 5, 0, 1)[..., None] * (1 - q); im = im * (1 - v) + im * np.float32([1.22, 1.03, .90]) * v                                            # pasto: menos mostaza, más verde
    l = luma(im); return np.clip((l + (im - l) * 1.10 - .46) * 1.14 + .47, 0, 1) * np.float32([.985, 1.0, 1.015])


@lru_cache(1)
def _planta():
    f = R / "render" / "planta" / "0000.png"
    if not f.exists(): return np.full((3840, 2160, 3), .2, np.float32)
    return cv2.imread(str(f)).astype(np.float32) / 255
def vista_planta(t):
    """Escala (px por metro) y posición del centro del altar en la vista cenital."""
    a = suave((t - 26.75) / 1.5); u = suave((t - 32.55) / 2.7); z = mz(mz(1080 / 124.2, 7.9, a), 7.28, u) * (1 + .006 * np.sin(max(t - 27, 0) * .35)); return z, mz(540, 562, u), mz(mz(860, 772, a), 934, u)
def p_planta(t):
    z, cx, cy = vista_planta(t); im = _planta(); s0 = 2160 / (E3.ALTO_CENIT * 20.25 / 24.0); e = s0 / z; M = np.float32([[e, 0, 1080 - cx * e], [0, e, 1920 - cy * e]]); o = cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), .5) if e > 1.3 else im, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    o = grada(o, "planta"); f = visible(t, 27.15, 33.4, .7, .9) * .62
    if f > 0: r = np.hypot(_g[0] - cx, _g[1] - cy) / z; k = np.clip((r - 57.2) / 3.5, 0, 1)[..., None]; o = o * (1 - k * f)
    return o


ESC6 = [(58.85, (1640, 2085, .424, 860)), (59.6, (1640, 2085, .424, 860)), (62.45, (1650, 2080, .436, 860)), (63.45, (1790, 2110, .79, 760)), (65.75, (1800, 2170, .84, 760)), (66.65, (1615, 2075, 1.30, 790)), (68.55, (1625, 2040, 1.40, 790)), (69.55, (1800, 1185, 1.18, 770)), (71.3, (1800, 1185, 1.26, 770))]
def cam6(t):
    T = [k[0] for k in ESC6]; i = min(max(int(np.searchsorted(T, t, "right")) - 1, 0), len(T) - 2); u = min(max((t - T[i]) / (T[i + 1] - T[i]), 0), 1); u = suave(u) if i in (2, 4, 6) else u; a, b = ESC6[i][1], ESC6[i + 1][1]; s = np.exp(mz(np.log(a[2]), np.log(b[2]), u)); return mz(a[0], b[0], u), mz(a[1], b[1], u), s, mz(a[3], b[3], u)
def p_escena6(t): return pieza(*cam6(t))
def p_perfil7(t): x, y, s = va(71.0, 73.6, PERFIL0, (1803, 1188, 1.38), t, 0); return penumbra(pieza(x, y, s), 985, 1120)


# comparación de ejes: dos planos separados por una franja, con el mismo eje vertical en x = 540
POSTE_X, Y_DIV = 1795, 800
def p_compara(t):
    im = np.zeros((H, W, 3), np.float32) + np.float32([.035, .032, .034]); z = mz(.560, .585, min(max((t - 73.4) / 5, 0), 1)); a = foto("pieza", POSTE_X / PZ_W, 1500 / PZ_H, z * PZ_H / H, 540, 415, W, 780); d = sale((t - 73.35) / .7); im[:780] = a * d + im[:780] * (1 - d)
    q = sale((t - 73.95) / .7); b = foto("pano", PANO_CX, PANO_CY, mz(.470, .487, min(max((t - 73.4) / 5, 0), 1)), 540, 205, W, 735); b = b * (1 - np.clip((np.arange(735, dtype=np.float32) - 560) / 175, 0, 1) ** 2)[:, None, None]; y0 = 820 + int((1 - q) * 60); im[y0:y0 + 735] = b * q + im[y0:y0 + 735] * (1 - q); return im


def cam7(t):
    u = suave((t - 78.5) / 1.9); x, y, s, oy = mz(1803, 1795, u), mz(1188, 1390, u), np.exp(mz(np.log(1.38), np.log(1.16), u)), mz(770, 790, u); s *= 1 + .07 * suave((t - 79.7) / 4.0); v = suave((t - 84.15) / 2.3); return x, mz(y, 1900, v), np.exp(mz(np.log(s), np.log(.70), v)), oy
def p_contacto(t): u = suave((t - 78.5) / 1.9); return penumbra(pieza(*cam7(t)), mz(985, 1700, u), mz(1120, 2100, u), 1 - u)
def p_campos(t): c = va(86.5, 91.2, (.66, 1.42), (.53, 1.30), t); return foto("loma", c[0], .5 / c[1] + .002, c[1])
def p_pano8(t): c = va(94.1, 96.5, (PANO_CX - .016,), (PANO_CX,), t); return foto("pano", c[0], .5, 1.0)
def p_cierre(t): u = (t - 96.25) / (FIN_R - 96.25); s = mz(1.20, PERFIL0[2], u); return penumbra(pieza(PERFIL0[0], PERFIL0[1], s), 985, 1120)
from plan import FIN_REF as FIN_R

PL = [(0, 1.30, 0, p_apertura), (1.22, 3.85, .0, p_cima), (3.55, 7.35, -.30, p_perfil2), (6.95, 9.95, -.40, p_3d("mapa_a")), (9.35, 13.35, .45, p_3d("mapa_b")), (12.75, 18.3, .50, p_loma), (17.78, 20.0, .40, p_iguana), (19.50, 26.72, .42, p_3d("grua")), (26.62, 46.0, .08, p_planta),
      (45.55, 52.75, .40, p_3d("ascenso")), (52.62, 59.3, .45, p_3d("corte")), (58.85, 71.35, -.50, p_escena6), (71.05, 73.75, .25, p_perfil7), (73.35, 78.6, -.34, p_compara), (78.25, 87.0, -.34, p_contacto), (86.45, 91.2, -.46, p_campos), (90.70, 94.7, .50, p_3d("patio")), (94.20, 96.65, .45, p_pano8), (96.20, FIN_R + 1, -.46, p_cierre)]


def imagen(t):
    o = None
    for a, b, f, p in PL:
        if not a <= t < b: continue
        if f < 0 and t - a < -f:
            k = (t - a) / -f; o = np.zeros((H, W, 3), np.float32) if o is None and k < .5 else o * (1 - suave(2 * k)) if k < .5 else p(t) * suave(2 * k - 1); continue
        k = suave((t - a) / f) if f > 0 else 1.0
        o = p(t) if k >= 1 else p(t) * k if o is None else o * (1 - k) + p(t) * k
    return o


# ---------- rótulos ----------
def rotulos(im, t):
    import rotulos as Q
    Q.dibuja(im, t, sys.modules[__name__])


def compone(n):
    t = (n + .5) / FPS; tr = a_ref(t); im = imagen(tr).astype(np.float32); G.sombra_sub(im, 1.0); rotulos(im, tr); G.subtitulo(im, t, SUBS, PAL); im = G.acabado(im, n); return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)


def tramo(a, b, sal):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-g", "30", "-threads", "1", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(sal)], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(compone(n).tobytes())
    p.stdin.close(); sys.exit(p.wait())


def main():
    q = argparse.ArgumentParser(); q.add_argument("--hoja"); q.add_argument("--salida", default=str(R / "render" / "hoja.jpg")); q.add_argument("--procesos", type=int, default=os.cpu_count()); q.add_argument("--desde", type=float, default=0); q.add_argument("--hasta", type=float, default=FIN); q.add_argument("--columnas", type=int, default=6); q.add_argument("--ancho", type=int, default=360); a = q.parse_args()
    if a.hoja:
        T = [float(x) for x in a.hoja.split(",")]; L = [cv2.resize(compone(int(x * FPS)), (a.ancho, a.ancho * 16 // 9), interpolation=cv2.INTER_AREA) for x in T]
        while len(L) % a.columnas and len(L) > a.columnas: L.append(np.zeros_like(L[0]))
        c = min(a.columnas, len(L)); cv2.imwrite(a.salida, np.vstack([np.hstack(L[i:i + c]) for i in range(0, len(L), c)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); return
    d = R / "render" / "tramos"; d.mkdir(parents=True, exist_ok=True); paso = 75; A, B = int(a.desde * FPS), int(round(a.hasta * FPS)); L = [(x, min(x + paso, N)) for x in range(0, N, paso) if x < B and x + paso > A]; viv = []
    for x, y in L:                                                        # tramos de 2,5 s en paralelo; permite rehacer solo una parte
        while len(viv) >= a.procesos: viv[0].join(); assert viv[0].exitcode == 0; viv.pop(0); print(f"tramo hasta {x/FPS:.1f} s", flush=True)
        p = Process(target=tramo, args=(x, y, d / f"{x:05d}.mp4")); p.start(); viv.append(p)
    for p in viv: p.join(); assert p.exitcode == 0
    F = [d / f"{x:05d}.mp4" for x in range(0, N, paso)]
    if not all(f.exists() for f in F): print("faltan tramos; no se une"); return
    (d / "lista.txt").write_text("".join(f"file '{f.name}'\n" for f in F)); une(d, R / "entregables" / SALIDA)


def une(d, sal, tasa="6800k"):
    """Une los tramos con la mezcla en dos pasadas; con esta tasa el archivo queda por debajo de 100 MB."""
    col = ["-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]; v = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-preset", "slow", "-b:v", tasa, "-maxrate", "13M", "-bufsize", "20M", "-g", "60", "-passlogfile", str(d / "pasada"), *col]
    ent = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(d / "lista.txt")]; tit = "¿Había voladores en Guachimontones?" + ("" if FINAL else " (borrador, pendiente de voz Azure)")
    subprocess.run([*ent, "-map", "0:v", *v, "-pass", "1", "-an", "-f", "null", os.devnull], check=True)
    subprocess.run([*ent, "-i", str(R / "audio" / "pistas" / "mezcla.wav"), "-map", "0:v", "-map", "1:a", *v, "-pass", "2", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", str(FIN), "-metadata", f"title={tit}", "-metadata", "artist=CHRONAX", "-metadata:s:a:0", "language=spa", str(sal)], check=True); print("listo", sal)


if __name__ == "__main__": main()
