"""Recorta las piezas de las fotografías (assets-src/fotos) y deja public/img/<id>.png con transparencia.
Solo se retira el fondo: la imagen de la pieza no se retoca."""
import sys, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from rembg import new_session, remove

R = pathlib.Path(__file__).resolve().parent.parent
E, S = R / 'assets-src/fotos', R / 'public/img'
LADO = 1500
s = new_session('isnet-general-use', providers=['CPUExecutionProvider'])
for f in sorted(E.glob('*.jpg')):
    if sys.argv[1:] and f.stem not in sys.argv[1:]:
        continue
    im = Image.open(f).convert('RGB')
    im.thumbnail((2000, 2000), Image.LANCZOS)
    a = np.asarray(remove(im, session=s, only_mask=True, post_process_mask=False)).astype(np.float32) / 255
    # se conserva el cuerpo principal, se cierran huecos espurios y se mete el borde un píxel para no arrastrar fondo
    m = a > 0.5
    lab, n = nd.label(m)
    if n > 1:
        t = nd.sum(m, lab, range(1, n + 1))
        a[~np.isin(lab, 1 + np.flatnonzero(t > 0.04 * t.max())) & m] = 0
    a = np.clip((nd.gaussian_filter(a, 1.0) - 0.55) / 0.35, 0, 1)
    y, x = np.nonzero(a > 0.02)
    c = (max(x.min() - 6, 0), max(y.min() - 6, 0), x.max() + 7, y.max() + 7)
    o = np.dstack([np.asarray(im), (a * 255).astype(np.uint8)])
    q = Image.fromarray(o, 'RGBA').crop(c)
    q.thumbnail((LADO, LADO), Image.LANCZOS)
    q.save(S / f'{f.stem}.png', optimize=True)
    print(f.stem, q.size, flush=True)
