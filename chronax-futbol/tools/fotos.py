"""Prepara las fotografías: recorte, tamaño, tono y mapa de profundidad para el relieve de cámara.

  python tools/fotos.py [clave ...]     lee fuentes/fotos/<clave>.jpg y fuentes/fotos/<clave>_d.npy (profundidad estimada con Depth Anything V2 Small)
"""
import pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; F, O = R / "fuentes/fotos", R / "public/img"; O.mkdir(parents=True, exist_ok=True)
# clave: (recorte x0, y0, x1, y1 en fracción, lado mayor en px)
T = (0, 0, 1, 1)
OBRA = {
    # estadios
    "aztnoche": (T, 1900), "aztnoche2": (T, 1900), "aztnoche4": (T, 1900), "azt86": (T, 1700), "cu": (T, 1900), "cu11": (T, 1900), "rivera": (T, 1700), "rivera6": (T, 1900), "rivera7": (T, 1900), "rivera8": (T, 1900), "placa": (T, 1500), "xstadio": (T, 1700),
    # afición
    "bandera": (T, 1700), "angel12": (T, 1700), "angel20": (T, 1700), "angelaire": (T, 1900), "tribuna": (T, 1900), "a28": (T, 1500), "luchadores": (T, 1500), "angel86": (T, 900),
    # selección
    "mex1930": (T, 700), "mex1970": (T, 1500), "mex1971": (T, 700), "hugo86": (T, 820), "salv70": (T, 700), "cer86": (T, 960), "roja26": (T, 1400), "j1953": (T, 1500), "j80": (T, 1700), "j26": (T, 1900), "q22a": (T, 720), "q22b": (T, 800), "q22c": (T, 800), "q22d": (T, 1700), "q22j": ((.42, .06, .88, 1), 1900),
    # juego de pelota
    "chichen": (T, 1700), "chichen2": (T, 1700), "tajin": (T, 1700), "montealban": (T, 1700), "tajinrel": ((.0, .0, 1, .94), 1700), "ulama1": (T, 1280), "ulama2": (T, 1280), "ulama3": (T, 968), "hule": (T, 1500), "anillo": (T, 1500), "anillo2": (T, 1600),
    # clubes
    "bc": (T, 1700), "bc58": (T, 1700), "bc72": (T, 1700), "mitla": (T, 1700), "mitla4": (T, 1700), "mitla10": (T, 1700), "mitlag": (T, 1700), "xcorona": (T, 626), "xgalindo": (T, 491), "sosa": (T, 960), "fidel": (T, 992), "cortes": (T, 947), "fuentes16": (T, 1128), "ochoa": (T, 1445),
    # balones y piezas
    "azt_ball": (T, 1280), "azt_ball3": (T, 1700), "azt_ball4": (T, 1700), "piedra": (T, 2048),
}
for k in sys.argv[1:] or OBRA:
    if not (F / f"{k}.jpg").exists(): print("falta", k); continue
    (x0, y0, x1, y1), lado = OBRA.get(k, ((0, 0, 1, 1), 1500)); im = cv2.imread(str(F / f"{k}.jpg")); h, w = im.shape[:2]; c = np.s_[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; a = im[c]; e = min(1, lado / max(a.shape[:2])); a = cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_AREA) if e < 1 else a
    cv2.imwrite(str(O / f"{k}.jpg"), a, [1, 88]); d = F / f"{k}_d.npy"
    if d.exists():
        d = cv2.resize(np.load(d), (w, h), interpolation=cv2.INTER_LINEAR)[c]; d = cv2.resize(d, (512, max(8, round(512 * d.shape[0] / d.shape[1]))), interpolation=cv2.INTER_AREA); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((3, 3))), (0, 0), 1.6); cv2.imwrite(str(O / f"{k}_h.jpg"), (np.clip(d, 0, 1) * 255).astype(np.uint8), [1, 94])
    print(k, a.shape[:2], "con relieve" if (O / f"{k}_h.jpg").exists() else "")
