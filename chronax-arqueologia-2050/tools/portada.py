"""Base de la portada: la misma vista de Teotihuacan, mitad fotografía actual y mitad reconstrucción hipotética."""
import json, sys
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "tools"))
from exr import lee, tono
D = R / "cache/claves/teo_foto"; J = json.loads((D / "recorte.json").read_text()); rgb, _, dep = lee(D / "k_0.exr")
z = np.minimum(dep, 9000); ha = np.where(dep > 9e4, 0, (1 - np.exp(-np.maximum(z - 250, 0) / 9000)) * .8)[..., None]; rgb = np.minimum(rgb, 12) * 2.1; rgb = rgb * (1 - ha) + np.array([1.0, .86, .68], np.float32) * ha; rec = (np.clip(tono(rgb), 0, 1)[..., ::-1] * 255).astype(np.uint8)
f = cv2.imread(str(R / "fotos-src/teotihuacan.jpg")); h, w = f.shape[:2]; f = f[:, round(w * J["x0"]):round(w * J["x1"])]
W, H = 1080, 1920; ancho = H * f.shape[1] / f.shape[0]; cx = .50                       # mismo recorte para las dos capas
def cap(i):
    e = cv2.resize(i, (round(ancho), H), interpolation=cv2.INTER_AREA if i.shape[0] > H else cv2.INTER_CUBIC); a = round((e.shape[1] - W) * cx); return e[:, a:a + W].astype(np.float32)
BAJA = 330      # la imagen baja para dejar cielo al título; arriba se prolonga el primer renglón, suavizado
def cielo(i): t = cv2.GaussianBlur(np.repeat(i[:12].mean(0, keepdims=True), 60, 0), (0, 0), 60)[:1]; r = np.arange(BAJA, dtype=np.float32)[:, None, None] / BAJA; e = i[:BAJA][::-1] * (r * .9) + np.repeat(t, BAJA, 0) * (1 - r * .9); return np.concatenate([e, i[:H - BAJA]])
a, b = cielo(cap(f)), cielo(cap(rec)); g = a.mean(-1, keepdims=True); a = np.clip(((g + (a - g) * .72) / 255) ** 1.12 * 235, 0, 255); x = np.arange(W, dtype=np.float32)[None, :, None]; y = np.arange(H, dtype=np.float32)[:, None, None]; c = 566 - (y - 960) * .10; d = x - c
m = np.clip(d / 2 + .5, 0, 1); o = a * (1 - m) + b * m; luz = np.exp(-(d / 2.6) ** 2) * .95 + np.exp(-np.abs(d) / 30) * .28; o = o + luz * np.array([255, 236, 190], np.float32)
cv2.imwrite(str(R / "public/img/portada-base.jpg"), np.clip(o, 0, 255).astype(np.uint8), [1, 94]); print("portada-base.jpg")
