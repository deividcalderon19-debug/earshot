"""Prepara las fotografías: recorte, tamaño, tono y mapa de profundidad para el relieve de cámara.

  python tools/fotos.py [clave ...]     lee fuentes/fotos/<clave>.jpg y fuentes/fotos/<clave>_d.npy (profundidad estimada con Depth Anything V2 Small)
"""
import pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; F, O = R / "fuentes/fotos", R / "public/img"; O.mkdir(parents=True, exist_ok=True)
# clave: (recorte x0, y0, x1, y1 en fracción, lado mayor en px)
OBRA = {"chavez": ((0, 0, 1, 1), 1700), "revueltas": ((0, 0, .92, 1), 1500), "reyes_c": ((0.01, .03, .99, .80), 1700), "reyes_b": ((.38, .02, 1, 1), 1500), "bonampak": ((0, 0, 1, 1), 1900), "florentino": ((.01, .01, .99, .99), 960),
        "cem2711": ((0, 0, 1, 1), 1900), "cem2839": ((0, 0, 1, 1), 1700), "cem2925": ((0, 0, 1, 1), 1700), "cem5349": ((0, 0, 1, 1), 1700), "cem5385": ((0, 0, 1, 1), 1600), "cem2778": ((0, 0, 1, 1), 1900), "cem2756": ((0, 0, 1, 1), 1600), "cem5305": ((0, 0, 1, 1), 1600), "cem2731": ((0, 0, 1, 1), 1600),
        "ba_1928": ((.03, .165, .97, .93), 1700), "ba_color": ((.015, .02, .985, .98), 960), "chichen_aereo": ((0, .1, 1, 1), 1900), "chichen_1932": ((.03, .03, .965, .97), 960), "montealban": ((0, 0, 1, 1), 3400), "uruapan": ((0, 0, 1, 1), 960), "herran": ((0.01, .01, .99, .99), 1700),
        "vasconcelos": ((0, 0, 1, 1), 700), "cu": ((0, 0, 1, 1), 1400), "palenque": ((0, 0, 1, 1), 1900)}
for k in sys.argv[1:] or OBRA:
    if not (F / f"{k}.jpg").exists(): print("falta", k); continue
    (x0, y0, x1, y1), lado = OBRA.get(k, ((0, 0, 1, 1), 1600)); im = cv2.imread(str(F / f"{k}.jpg")); h, w = im.shape[:2]; c = np.s_[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; a = im[c]; e = min(1, lado / max(a.shape[:2])); a = cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_AREA) if e < 1 else a
    cv2.imwrite(str(O / f"{k}.jpg"), a, [1, 88]); d = F / f"{k}_d.npy"
    if d.exists():
        d = cv2.resize(np.load(d), (w, h), interpolation=cv2.INTER_LINEAR)[c]; d = cv2.resize(d, (512, max(8, round(512 * d.shape[0] / d.shape[1]))), interpolation=cv2.INTER_AREA); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((3, 3))), (0, 0), 1.6); cv2.imwrite(str(O / f"{k}_h.jpg"), (np.clip(d, 0, 1) * 255).astype(np.uint8), [1, 94])
    print(k, a.shape[:2], "con relieve" if (O / f"{k}_h.jpg").exists() else "")
