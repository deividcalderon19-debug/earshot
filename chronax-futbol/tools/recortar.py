"""Siluetas y profundidad de las fotografías.

  python3 tools/recortar.py silueta clave ...       fuentes/met/<clave>.jpg    -> public/img/<clave>.png  (IS-Net)
  python3 tools/recortar.py calida clave ...        igual, para piezas de barro sobre fondo gris: separa por color (GrabCut)
  python3 tools/recortar.py profundidad clave ...   fuentes/fotos/<clave>.jpg  -> fuentes/fotos/<clave>_d.npy  (Depth Anything V2)

Los pesos en ONNX se descargan aparte y se colocan en fuentes/modelos/isnet.onnx y fuentes/modelos/da2.onnx.
La profundidad es estimada: da relieve al movimiento de cámara y no agrega nada a la imagen.
"""
import pathlib
import sys

import cv2
import numpy as np
import onnxruntime as ort

R = pathlib.Path(__file__).resolve().parent.parent
F = R / "fuentes"


def red(n):
    o = ort.SessionOptions(); o.intra_op_num_threads = 2; s = ort.InferenceSession(str(F / f"modelos/{n}.onnx"), o)
    return lambda x: s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()


def silueta(claves):
    f = red("isnet")
    for k in claves:
        im = cv2.imread(str(F / f"met/{k}.jpg")); x = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32); y = f(x / x.max() - 0.5); y = y[0] if y.ndim == 3 else y; y = (y - y.min()) / (y.max() - y.min())
        a = np.clip((cv2.resize(y, im.shape[1::-1], interpolation=cv2.INTER_CUBIC) - 0.35) / 0.4, 0, 1); _, l, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8)); m = cv2.dilate((l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8), np.ones((9, 9)))   # solo la pieza mayor
        a = cv2.GaussianBlur(cv2.erode((a * m * 255).astype(np.uint8), np.ones((3, 3))), (0, 0), 1.1); ys, xs = np.where(a > 20); o = np.dstack([im, a])[max(0, ys.min() - 6):ys.max() + 6, max(0, xs.min() - 6):xs.max() + 6]; e = 1150 / max(o.shape[:2])
        cv2.imwrite(str(R / f"public/img/{k}.png"), cv2.resize(o, None, fx=e, fy=e, interpolation=cv2.INTER_AREA) if e < 1 else o); print(k, o.shape)


def calida(claves):
    """La red dejó sin una pierna al jugador de Colima; aquí la pieza se separa porque el barro es más cálido que el fondo."""
    for k in claves:
        im = cv2.imread(str(F / f"met/{k}.jpg")); s = cv2.resize(im, None, fx=1400 / im.shape[0], fy=1400 / im.shape[0], interpolation=cv2.INTER_AREA); H = len(s); c = s[..., 2].astype(np.float32) - s[..., 0]
        m = np.full(s.shape[:2], cv2.GC_PR_BGD, np.uint8); m[c > 22] = cv2.GC_PR_FGD; m[c > 60] = cv2.GC_FGD; m[c < 6] = cv2.GC_BGD; m[:int(0.06 * H)] = m[int(0.985 * H):] = cv2.GC_BGD
        cv2.grabCut(s, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); a = np.isin(m, (1, 3)).astype(np.uint8); a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5))), cv2.MORPH_CLOSE, np.ones((9, 9)))
        _, l, st, _ = cv2.connectedComponentsWithStats(a); a = (l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(1 - a)
        for i in range(1, n):
            if st[i, 4] < 900: a[l == i] = 1      # tapa huecos menores
        a = cv2.GaussianBlur(cv2.erode(a * 255, np.ones((3, 3))), (0, 0), 1.2); ys, xs = np.where(a > 20); o = np.dstack([s, a])[ys.min() - 6:ys.max() + 6, xs.min() - 6:xs.max() + 6]; e = 1150 / max(o.shape[:2])
        cv2.imwrite(str(R / f"public/img/{k}.png"), cv2.resize(o, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)); print(k, o.shape)


def profundidad(claves):
    f, M, D = red("da2"), np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])
    for k in claves:
        im = cv2.imread(str(F / f"fotos/{k}.jpg")); h, w = im.shape[:2]; e = 700 / min(h, w); W, H = [min(1610, max(14, round(q * e / 14) * 14)) for q in (w, h)]; d = f((cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)[..., ::-1] / 255 - M) / D)
        a, b = np.percentile(d, [1, 99]); np.save(F / f"fotos/{k}_d.npy", np.clip((d - a) / (b - a), 0, 1).astype(np.float32)); print(k, d.shape)


if __name__ == "__main__":
    {"silueta": silueta, "calida": calida, "profundidad": profundidad}[sys.argv[1]](sys.argv[2:])
