"""hoja de contacto con las claves rendidas: python tools/hoja_claves.py salida.jpg toma [toma …]"""
import os, sys, json, glob
import numpy as np, OpenEXR
from PIL import Image
from pathlib import Path
def lee(f):
    rgb = z = None
    with OpenEXR.File(str(f)) as e:
        for p in e.parts:
            for k, v in p.channels.items():
                if 'Combined' in k: rgb = v.pixels[..., :3]
                if 'Depth' in k: z = v.pixels
    if z is not None and z.ndim == 3: z = z[..., 0]
    return np.ascontiguousarray(rgb.astype(np.float32)), np.ascontiguousarray(z.astype(np.float32))
def tono(x, exp=1.0):
    x = np.maximum(x * exp, 0); a, b, c, d, e = 2.51, .03, 2.43, .59, .14
    x = x * .72; y = np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1); return y ** (1 / 2.2)
if __name__ == '__main__':
    R = Path(os.environ.get('CLAVES', Path(__file__).resolve().parent.parent / 'cache/claves')); ims = []
    for t in sys.argv[2:]:
        for f in sorted(glob.glob(str(R / t / '*.exr'))):
            im = Image.fromarray((tono(lee(f)[0]) * 255).astype('uint8')); im.thumbnail((int(os.environ.get('ANCHO', 330)), 1900)); ims.append(im)
    w = sum(i.width + 4 for i in ims); h = max(i.height for i in ims); n = int(os.environ.get('COL', 99)); filas = [ims[i:i + n] for i in range(0, len(ims), n)]
    s = Image.new('RGB', (max(sum(i.width + 4 for i in f) for f in filas), h * len(filas)))
    for j, f in enumerate(filas):
        x = 0
        for i in f: s.paste(i, (x, j * h)); x += i.width + 4
    s.save(sys.argv[1], quality=88)
