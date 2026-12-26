"""Textura cilíndrica del tlalpanhuéhuetl de Malinalco a partir de una fotografía frontal (Álvaro de la Paz Franco, CC0).
Desenrolla la mitad visible y la repite en espejo para el dorso. Escribe public/tex/huehuetl.jpg, huehuetl_n.jpg y el perfil del tronco."""
import json, pathlib
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent
im = cv2.imread(str(R / "fuentes/fotos/huehuetl.jpg")); H, W = im.shape[:2]; k = H / 1440
# contorno medido sobre la foto (altura de los bordes, izquierda, derecha) en píxeles de la versión de 1440
P = np.array([[165, 272, 752], [230, 266, 756], [330, 260, 759], [450, 253, 761], [600, 248, 763], [760, 246, 762], [900, 250, 757], [1010, 258, 746], [1110, 270, 728], [1200, 291, 703], [1262, 316, 676]], float)
v = np.linspace(P[0, 0], P[-1, 0], 1400); izq, der = np.interp(v, P[:, 0], P[:, 1]), np.interp(v, P[:, 0], P[:, 2])
comba = np.interp(v, [165, 810, 1262], [-58, 12, 100])                       # cuánto baja o sube el centro respecto a los bordes
A = 1400; th = np.linspace(-np.pi / 2, np.pi / 2, A) * 0.90
cx, r = ((izq + der) / 2)[:, None], ((der - izq) / 2)[:, None]
X = (cx + r * np.sin(th)[None]) * k; Y = (v[:, None] + comba[:, None] * np.cos(th)[None]) * k
t = cv2.remap(im, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_CUBIC).astype(np.float32)
# igualar la iluminación y quitar el velo rojo de los reflejos
g = cv2.GaussianBlur(t, (0, 0), 90); t = np.clip((t - g) * 1.45 + np.array([38, 66, 104]) * (0.72 + 0.28 * g.mean(2, keepdims=True) / g.mean()), 0, 255)
lum = cv2.cvtColor(t.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); tono = np.array([0.36, 0.62, 1.0]); t = 0.35 * t + 0.65 * (lum[..., None] * tono * 1.12)
yy = np.linspace(0, 1, 1400)[:, None]; claro = lum > 118
hueco = claro & (yy > .90) & (np.abs(th)[None] < .42); t[cv2.dilate(hueco.astype(np.uint8), np.ones((9, 9))) > 0] = (6, 9, 13)      # luz que pasa entre los pies
pies = np.array([[178, 324], [276, 324], [246, 381], [253, 406], [264, 467], [180, 467], [204, 406], [213, 381]], np.float32) * 3; mk = np.zeros((1400, 1400), np.uint8); cv2.fillPoly(mk, [pies.astype(np.int32)], 255); mk = cv2.GaussianBlur(mk, (0, 0), 4)[..., None] / 255.; t = t * (1 - mk) + np.array([4, 6, 9]) * mk; lum = lum * (1 - mk[..., 0])      # vano entre los pies
q = np.clip((np.abs(th)[None] - 1.12) / .28, 0, 1)[..., None]; t = t * (1 - q) + np.minimum(t, np.array([30, 50, 82]) * (.6 + .5 * lum[..., None] / 255)) * q      # bordes con reflejo del museo
fr = np.concatenate([t, t[:, ::-1]], 1)
hz = cv2.GaussianBlur(cv2.cvtColor(fr.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.6); hz -= cv2.GaussianBlur(hz, (0, 0), 26)
gx, gy = cv2.Sobel(hz, cv2.CV_32F, 1, 0), cv2.Sobel(hz, cv2.CV_32F, 0, 1); n = np.dstack([-gx * .028, gy * .028, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
cv2.imwrite(str(R / "public/tex/huehuetl.jpg"), fr.clip(0, 255).astype(np.uint8), [1, 90]); cv2.imwrite(str(R / "public/tex/huehuetl_n.jpg"), ((n[..., ::-1] * .5 + .5) * 255).astype(np.uint8), [1, 92])
print(json.dumps([[round(float((d - i) / 2 / 263), 3), round(float((P[-1, 0] - y) / 526), 3)] for y, i, d in P]))
