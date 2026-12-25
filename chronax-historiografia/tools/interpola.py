"""Genera los cuadros intermedios de una toma de Blender con RIFE 4.9 (ONNX, CPU; pesos con licencia MIT).

Blender renderiza uno de cada N cuadros (--paso N); aquí se calculan los que faltan entre cada par.
Uso: python tools/interpola.py <modelo.onnx> <toma> [<toma> ...]   (p. ej. e1a e1b)
"""
import sys
from pathlib import Path
import numpy as np
import onnxruntime as ort
from PIL import Image

R = Path(__file__).resolve().parent.parent
o = ort.SessionOptions(); o.intra_op_num_threads = 4
ses = ort.InferenceSession(sys.argv[1], o, providers=["CPUExecutionProvider"])


def lee(p):
    a = np.asarray(Image.open(p).convert("RGB"), np.float32).transpose(2, 0, 1)[None] / 255
    h, w = a.shape[2:]
    return np.pad(a, ((0, 0), (0, 0), (0, -h % 64), (0, -w % 64)), "edge"), h, w


for toma in sys.argv[2:]:
    d = Path(toma) if "/" in toma else R / "public" / "blender" / toma
    base = sorted(int(p.stem) for p in d.glob("[0-9]*.jpg") if not (d / f"{p.stem}.int").exists())
    n = 0
    for a, b in zip(base, base[1:]):
        if b - a < 2:
            continue
        A = B = None
        for k in range(a + 1, b):
            sal = d / f"{k:04d}.jpg"
            if sal.exists():
                continue
            if A is None:
                (A, h, w), (B, _, _) = lee(d / f"{a:04d}.jpg"), lee(d / f"{b:04d}.jpg")
            y = ses.run(None, {"img0": A, "img1": B, "timestep": np.array([(k - a) / (b - a)], np.float32)})[0][0]
            Image.fromarray((y[:, :h, :w].clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)).save(sal, quality=95)
            (d / f"{k:04d}.int").touch()  # marca de cuadro interpolado
            n += 1
    print(f"{toma}: {n} cuadros interpolados", flush=True)
