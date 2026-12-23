"""Prepara texturas a partir de las fotografías: páginas del códice enderezadas, relieves con mapa de
normales derivado de la luminancia (para mover la luz sobre la foto) y mapa físico de Mesoamérica.

  python3 tools/texturas.py [codice|relieves|fotos ...]
"""
import json, pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent
F, T = R / "fuentes/fotos", R / "public/tex"; T.mkdir(parents=True, exist_ok=True)
lee = lambda k: cv2.imread(str(F / f"{k}.jpg"))
def ajusta(im, m):
    e = m / max(im.shape[:2]); return cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA) if e < 1 else im
def jpg(n, im, q=88): cv2.imwrite(str(T / f"{n}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, q]); print(n, im.shape)

def codice():
    im = lee("nuttall"); e = im.shape[1] / 1920
    Q = [[(122, 127), (578, 309), (540, 631), (32, 462)], [(579, 309), (941, 113), (941, 470), (542, 631)],
         [(947, 113), (1326, 292), (1367, 614), (946, 468)], [(1329, 291), (1775, 101), (1898, 440), (1369, 611)]]
    for i, q in enumerate(Q, 1):
        W, H = 1000, 780
        M = cv2.getPerspectiveTransform(np.float32(q) * e, np.float32([(0, 0), (W, 0), (W, H), (0, H)]))
        p = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LANCZOS4)
        p = cv2.addWeighted(p, 1.35, cv2.GaussianBlur(p, (0, 0), 2.2), -0.35, 0)
        jpg(f"nuttall_{i}", p, 90)

def normal(im, fuerza, r1=1.2, r2=14):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    h = cv2.GaussianBlur(g, (0, 0), r1) - 0.75 * cv2.GaussianBlur(g, (0, 0), r2)      # quita la iluminación de la toma
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    n = np.dstack([-gx * fuerza, gy * fuerza, np.ones_like(g)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    alt = cv2.GaussianBlur(h, (0, 0), 3); alt = (alt - np.percentile(alt, 1)) / (np.percentile(alt, 99) - np.percentile(alt, 1))
    return ((n[..., ::-1] * 0.5 + 0.5) * 255).astype(np.uint8), (np.clip(alt, 0, 1) * 255).astype(np.uint8)

def relieves():
    for k, (caja, m, f) in {"xochi_serpiente": ((0, 0, 1, 1), 1500, 3.2), "tizoc": ((.03, .03, .97, .92), 1500, 3), "glifos_muro": ((0, 0, 1, 1), 1500, 3),
                            "glifo_01": ((.14, .06, .82, .93), 1000, 3), "glifo_02": ((.14, .06, .86, .97), 1000, 3), "piedra_sol": ((0, 0, 1, 1), 1600, 3)}.items():
        im = lee(k); h, w = im.shape[:2]; im = ajusta(im[int(caja[1] * h):int(caja[3] * h), int(caja[0] * w):int(caja[2] * w)], m)
        n, a = normal(im, f); jpg(k, im); jpg(k + "_n", n, 92); jpg(k + "_h", cv2.resize(a, None, fx=.5, fy=.5), 90)

def fotos():
    for k in "tajin tikal montealban palenque tepantitla_sacerdote tepantitla_monte tepantitla_juegos cacaxtla_ave cacaxtla_ave3 pakal_b pakal estuco_palenque xochi_templo tlalocan serpiente_teo".split():
        jpg(k, ajusta(lee(k), 1500 if k.startswith(("tepan", "cacax", "tikal")) else 1300), 86)

for f in sys.argv[1:] or ["codice", "relieves", "fotos"]: globals()[f]()
