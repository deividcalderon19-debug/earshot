"""Fotografías con movimiento de cámara 2,5D a partir de su mapa de profundidad. No se añade ni se borra nada de la imagen."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2

R = Path(__file__).resolve().parent.parent; W, H = 1080, 1920
DATOS = json.loads((R / "guion" / "fotos.json").read_text())
# ajuste de color por foto: (temperatura, saturación, contraste, gamma). Las diapositivas antiguas están viradas al azul o al verde.
AJUSTE = dict(aguada_agua=(.05, 1.02, 1.04, .86), aguada_seca=(.07, 1.0, 1.02, .80), panoramica=(.03, .95, 1.0, .88), adivino_monjas=(.02, .95, 1.02, .84), xkipche=(.03, 1.05, 1.06, .78), mascaron_oeste=(.03, .96, 1.0, 1.0),
              adivino_este=(.02, .92, 1.0, .92), monjas_oeste=(.02, 1.08, 1.05, .95), monjas_detalle=(.02, 1.08, 1.05, .98), gobernador=(0, .96, 1.0, 1.0), mascaron_torre=(.02, .95, 1.03, 1.02), mascaron_esquina=(.02, .95, 1.02, 1.0), gran_piramide=(.03, .96, .98, 1.0), adivino_selva=(.05, .96, 1.04, .98))
_g = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


@lru_cache(6)
def carga(k):
    im = cv2.imread(str(R / "fotografias" / DATOS[k]["archivo"])).astype(np.float32) / 255; t, s, c, g = AJUSTE.get(k, (0, 1, 1, 1))
    im = im ** g; im[..., 2] *= 1 + t; im[..., 0] *= 1 - t; l = im @ np.float32([.114, .587, .299]); im = l[..., None] + (im - l[..., None]) * s; im = (im - .45) * c + .45
    if k == "aguada_seca": u = np.clip(1 - im.mean(2) / .32, 0, 1)[..., None]; im = im * (1 - u) + (im @ np.float32([.2, .4, .4]))[..., None] * np.float32([.92, 1.0, .98]) * u   # sombras viradas al verde en la diapositiva
    if k == "adivino_este": u = np.clip((im[..., 0] - im[..., 2]) * 1.6, 0, 1)[..., None] * .45; l = (im @ np.float32([.114, .587, .299]))[..., None]; im = im * (1 - u) + (l * np.float32([1.32, 1.06, .82]) + .06) * u   # cielo menos violáceo
    d = cv2.imread(str(R / "render" / "profundidad" / f"{k}.png"), -1).astype(np.float32) / 65535
    d = cv2.dilate(d, np.ones((7, 7))); d = cv2.GaussianBlur(d, (0, 0), 3.0)      # bordes sin desgarros
    return np.clip(im, 0, 1).astype(np.float32), d


@lru_cache(6)
def _reducida(k, f): im = carga(k)[0]; return cv2.resize(im, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA)


def foto(k, cx, cy, alto, px=0.0, py=0.0, d0=.35, giro=0.0):
    """Encuadre vertical. cx, cy: centro en fracción de la imagen; alto: parte de la altura de la foto que se ve; px, py: paralaje (fracción de ancho)."""
    im, d = carga(k); h, w = im.shape[:2]; e = alto * h / H                       # píxeles de foto por píxel de salida
    cx = min(max(cx * w, e * W / 2 + 2), w - e * W / 2 - 2); cy = min(max(cy * h, e * H / 2 + 2), h - e * H / 2 - 2)
    X = (_g[0] - W / 2) * e; Y = (_g[1] - H / 2) * e
    if giro: c, s = np.cos(giro), np.sin(giro); X, Y = X * c - Y * s, X * s + Y * c
    X = X + cx; Y = Y + cy; sx, sy = X, Y; kx, ky = d.shape[1] / w, d.shape[0] / h
    if px or py:
        for _ in range(3):                                                        # mapeo inverso: se busca el punto de origen por aproximaciones
            D = cv2.remap(d, sx * kx, sy * ky, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - d0; sx = X - D * px * W * e; sy = Y - D * py * W * e
    if e > 1.3: im = _reducida(k, 2 if e > 2 else 1.5); f = im.shape[1] / w; sx, sy = sx * f, sy * f
    o = cv2.remap(im, sx, sy, cv2.INTER_CUBIC if e < 1.1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if e < .8: b = cv2.GaussianBlur(o, (0, 0), 1.6); o = o + (o - b) * .45         # enfoque leve cuando hay ampliación
    return np.clip(o, 0, 1)

