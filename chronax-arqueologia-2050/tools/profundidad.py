"""Mapa de profundidad estimado de cada imagen para el paralaje (Depth Anything V2 Small, Apache 2.0).
Uso: python tools/profundidad.py archivo.jpg …   → cache/prof/<nombre>.png, claro = cerca"""
import sys, os
from pathlib import Path
import cv2, numpy as np, torch
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
R = Path(__file__).resolve().parent.parent; D = R / "cache/prof"; D.mkdir(parents=True, exist_ok=True); torch.set_num_threads(int(os.environ.get("HILOS", 2)))
F = [Path(f) for f in sys.argv[1:] if not (D / f"{Path(f).stem}.png").exists()]
if F:
    M = os.environ.get("MODELO", "depth-anything/Depth-Anything-V2-Small-hf"); p = AutoImageProcessor.from_pretrained(M); m = AutoModelForDepthEstimation.from_pretrained(M).eval()
    for f in F:
        im = cv2.imread(str(f))[..., ::-1]; h, w = im.shape[:2]; k = 1100 / max(h, w); q = cv2.resize(im, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
        with torch.no_grad(): d = m(**p(images=q, return_tensors="pt")).predicted_depth[0].numpy()
        a, b = np.percentile(d, (1, 99.5)); d = np.clip((d - a) / (b - a), 0, 1).astype(np.float32); d = cv2.resize(d, (round(w * k), round(h * k)), interpolation=cv2.INTER_CUBIC); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((7, 7))), (0, 0), 2.6); cv2.imwrite(str(D / f"{f.stem}.png"), (np.clip(d, 0, 1) * 65535).astype(np.uint16)); print(f.stem, flush=True)
