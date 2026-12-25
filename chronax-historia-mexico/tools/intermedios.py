"""Completa los cuadros impares de los mapas por flujo óptico entre los dos vecinos ya pintados.
El relieve es rígido y la cámara lenta, así que el cuadro intermedio no se distingue del calculado."""
import json, sys
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parent.parent; cv2.setNumThreads(1)
def medio(a, b, fl):
    h, w = a.shape[:2]; m = lambda x: cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    ga, gb = m(a), m(b); G = lambda p, q: cv2.resize(fl.calc(p, q, None), (w, h)) * 2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); f1, f2 = G(ga, gb), G(gb, ga)
    A = cv2.remap(a, xx - f1[..., 0] / 2, yy - f1[..., 1] / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, xx - f2[..., 0] / 2, yy - f2[..., 1] / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A, .5, B, .5, 0)
if __name__ == "__main__":
    k, n = map(int, (sys.argv[1] if len(sys.argv) > 1 else "1/1").split("/")); fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    L = [q for q in json.load(open(R / "src/data/planos.json"))["planos"] if q["tipo"] == "mapa"]
    for q in L[k - 1::n]:
        d = R / "public/cache" / q["id"]; h = 0
        for i in range(1, q["n"] - 1, 2):
            s, a, b = (d / f"{j:05d}.jpg" for j in (i, i - 1, i + 1))
            if s.exists() or not (a.exists() and b.exists()): continue
            cv2.imwrite(str(s), medio(cv2.imread(str(a)), cv2.imread(str(b)), fl), [cv2.IMWRITE_JPEG_QUALITY, 92]); h += 1
        if h: print(q["id"], h, flush=True)
