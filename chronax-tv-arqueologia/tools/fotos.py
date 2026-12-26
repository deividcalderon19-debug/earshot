"""Prepara las fotografías: recorte, tamaño, tono y mapa de profundidad para el relieve de cámara.

  python tools/fotos.py [clave ...]     lee fuentes/fotos/<clave>.jpg y fuentes/fotos/<clave>_d.npy (profundidad estimada con Depth Anything V2 Small)
"""
import pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; F, O = R / "fuentes/fotos", R / "public/img"; O.mkdir(parents=True, exist_ok=True)
# clave: (recorte x0, y0, x1, y1 en fracción, lado mayor en px)
T = (0, 0, 1, 1)
OBRA = {
    # 1964
    "tlaloc34": ((.035, .02, .965, .975), 1000), "tlaloc34b": (T, 1500), "tlaloc74": ((.01, .02, .985, .985), 1700), "mna74": (T, 1300), "coatlinchan": (T, 1000), "catedral68": (T, 1500), "zocalo60": ((.02, .02, .98, .96), 960),
    # 1978
    "coy78a": (T, 1800), "coy78b": (T, 1800), "coy78c": (T, 1354), "coy78d": (T, 1800), "tmcatedral": (T, 1800), "matos14": (T, 1400), "zocalo80": (T, 1500),
    # sitios
    "teotihuacan": (T, 1600), "paquime": (T, 1500), "montealban": (T, 1500), "tzintzuntzan": (T, 1500), "palenque": (T, 1500), "chichen": (T, 1300), "catedralaerea2": (T, 1700),
    # historia de la arqueología y sala de museo
    "porfirio1906": ((.0, .06, 1, 1), 1200), "xolalpan2": ((.03, .03, .97, .97), 1300), "teo32a": ((.01, .01, .99, .99), 1300), "tepantitla": (T, 1300), "atetelco": (T, 900), "maqueta": (T, 1300), "mercado": ((0, .05, 1, 1), 1500), "mercado2": (T, 1300),
    "reinaroja": (T, 1500), "ajuar4": (T, 1300), "nino": (T, 1500), "excavan": (T, 1000),
    # presente
    "pueblos": (T, 1500), "tequio6": (T, 1000), "trique": (T, 1200),
}
for k in sys.argv[1:] or OBRA:
    if not (F / f"{k}.jpg").exists(): print("falta", k); continue
    (x0, y0, x1, y1), lado = OBRA.get(k, ((0, 0, 1, 1), 1500)); im = cv2.imread(str(F / f"{k}.jpg")); h, w = im.shape[:2]; c = np.s_[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; a = im[c]; e = min(1, lado / max(a.shape[:2])); a = cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_AREA) if e < 1 else a
    cv2.imwrite(str(O / f"{k}.jpg"), a, [1, 88]); d = F / f"{k}_d.npy"
    if d.exists():
        d = cv2.resize(np.load(d), (w, h), interpolation=cv2.INTER_LINEAR)[c]; d = cv2.resize(d, (512, max(8, round(512 * d.shape[0] / d.shape[1]))), interpolation=cv2.INTER_AREA); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((3, 3))), (0, 0), 1.6); cv2.imwrite(str(O / f"{k}_h.jpg"), (np.clip(d, 0, 1) * 255).astype(np.uint8), [1, 94])
    print(k, a.shape[:2], "con relieve" if (O / f"{k}_h.jpg").exists() else "")
