"""Mapa de profundidad de cada fotografía para el paralaje (Depth Anything V2 Small, Apache 2.0).
Uso: python tools/profundidad.py modelo.onnx [nombre …]   → public/prof/<nombre>.png, claro = cerca"""
import sys
from pathlib import Path
import cv2, numpy as np, onnxruntime as ort
R = Path(__file__).resolve().parent.parent; D = R / "public/prof"; D.mkdir(exist_ok=True)
op = ort.SessionOptions(); op.intra_op_num_threads = 2; s = ort.InferenceSession(sys.argv[1], op, providers=["CPUExecutionProvider"])
for f in ([R / f"public/img/{n}.jpg" for n in sys.argv[2:]] or sorted((R / "public/img").glob("*.jpg"))):
    o = D / f"{f.stem}.png"
    if o.exists(): continue
    im = cv2.imread(str(f))[..., ::-1]; h, w = im.shape[:2]; k = 518 / min(w, h); k = min(k, 1100 / max(w, h)); q = cv2.resize(im, (round(w * k / 14) * 14, round(h * k / 14) * 14), interpolation=cv2.INTER_AREA)
    x = (q.astype(np.float32) / 255 - [.485, .456, .406]) / [.229, .224, .225]; d = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    a, b = np.percentile(d, (1, 99.5)); d = np.clip((d - a) / (b - a), 0, 1); e = 960 / max(w, h); d = cv2.resize(d.astype(np.float32), (round(w * e), round(h * e)), interpolation=cv2.INTER_CUBIC)
    d = cv2.GaussianBlur(cv2.dilate(d, np.ones((7, 7))), (0, 0), 3.2); cv2.imwrite(str(o), (np.clip(d, 0, 1) * 255).astype(np.uint8)); print(f.stem, flush=True)
