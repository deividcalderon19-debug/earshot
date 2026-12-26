"""Relieve de la Cuenca de México a partir de los mosaicos públicos de elevación (Terrarium, AWS Open Data).

  python3 tools/cuenca.py cuenca.npy cuenca.json     escribe public/tex/cuenca_h.png, public/tex/cuenca.jpg y src/data/cuenca.json

El color combina altitud y sombreado. La mancha clara de la parte baja señala la planicie lacustre de forma aproximada (cota menor de 2242 m).
"""
import json, pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent
E = np.load(sys.argv[1]).astype(np.float32); m = json.load(open(sys.argv[2]))
E = np.maximum(E, 2050); H = np.clip((E - 2200) / (5450 - 2200), 0, 1)
cv2.imwrite(str(R / "public/tex/cuenca_h.png"), (cv2.resize(cv2.GaussianBlur(H, (0, 0), 1.0), (768, 768), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8))
S = cv2.GaussianBlur(E, (0, 0), 0.8); gy, gx = np.gradient(S, 55.0); n = np.dstack([-gx * 2.4, -gy * 2.4, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
L = np.array([-.55, -.60, .58]); som = np.clip((n @ (L / np.linalg.norm(L))), 0, 1)
cot = np.array([2200, 2242, 2300, 2600, 3000, 3500, 4100, 4700, 5450], np.float32)
col = np.array([[140, 138, 112], [150, 142, 112], [142, 118, 82], [116, 98, 62], [84, 84, 54], [66, 74, 50], [112, 96, 74], [196, 184, 168], [240, 236, 228]], np.float32)
C = np.dstack([np.interp(E, cot, col[:, k]) for k in range(3)]) * (0.34 + 0.98 * som[..., None])
r = np.random.default_rng(5); C += cv2.GaussianBlur(r.normal(0, 1, E.shape).astype(np.float32), (0, 0), 1.2)[..., None] * 9
cv2.imwrite(str(R / "public/tex/cuenca.jpg"), np.clip(C, 0, 255).astype(np.uint8)[:, :, ::-1], [1, 90])
json.dump(m, open(R / "src/data/cuenca.json", "w")); print("listo", E.shape)
