"""Mapas de profundidad para el parallax de grabados, calles y vistas (no se usa en retratos).

Uso: python tools/profundidad.py <depth-anything-v2-small.onnx> [nombre...]
Escribe public/prof/<nombre>.jpg: blanco = cerca, negro = lejos.
"""
import sys
from pathlib import Path
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter

R = Path(__file__).resolve().parent.parent
D = R / "public" / "prof"
D.mkdir(exist_ok=True)
NOM = sys.argv[2:] or ["nebel_plaza", "tren_queretaro", "tren_estacion", "catedral_1880s", "catedral_2024", "correos", "mercado", "fuego_1911",
                       "orizaba_cardado", "orizaba_hilado", "jalapa_1903", "colmex_edificio", "m68_60", "m68_54", "m68_37", "m68_16", "m68_48", "m68_09", "m68_44"]
op = ort.SessionOptions()
op.intra_op_num_threads = 2
s = ort.InferenceSession(sys.argv[1], op, providers=["CPUExecutionProvider"])
for n in NOM:
    im = Image.open(R / "public" / "img" / f"{n}.jpg").convert("RGB")
    w, h = im.size
    k = 518 / min(w, h)
    q = im.resize((round(w * k / 14) * 14, round(h * k / 14) * 14), Image.BICUBIC)
    x = (np.asarray(q, np.float32) / 255 - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    a, b = np.percentile(d, (1, 99.5))
    d = np.clip((d - a) / (b - a), 0, 1)
    m = Image.fromarray((d * 255).astype("uint8")).resize((960, round(960 * h / w)), Image.BICUBIC)
    # el primer plano se dilata un poco para que el borde no arrastre al fondo, y se suaviza
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5))
    m.save(D / f"{n}.jpg", quality=92)
    print(n, q.size, flush=True)
