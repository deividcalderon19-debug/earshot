"""Mapas de profundidad relativa (Depth Anything V2 Small, Apache-2.0) para el movimiento 2,5D de las fotografías."""
import json, os
from pathlib import Path
import numpy as np, cv2
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
R = Path(__file__).resolve().parent.parent; D = R / "render" / "profundidad"; D.mkdir(parents=True, exist_ok=True)
import onnxruntime as ort
from huggingface_hub import hf_hub_download
s = ort.InferenceSession(hf_hub_download("onnx-community/depth-anything-v2-small", "onnx/model.onnx"), providers=["CPUExecutionProvider"])
for k, v in json.loads((R / "guion" / "fotos.json").read_text()).items():
    f = D / f"{k}.png"
    if k.startswith("ref_") or f.exists(): continue
    im = cv2.imread(str(R / "fotografias" / v["archivo"])); h, w = im.shape[:2]; e = 756 / min(h, w); H, W = [int(round(x * e / 14)) * 14 for x in (h, w)]
    x = cv2.cvtColor(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; x = ((x - (.485, .456, .406)) / (.229, .224, .225)).transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {s.get_inputs()[0].name: x})[0][0]; lo, hi = np.percentile(d, [.5, 99.5]); d = np.clip((d - lo) / (hi - lo), 0, 1)
    cv2.imwrite(str(f), (d * 65535).astype(np.uint16)); print(k, d.shape, flush=True)
