"""Ocho cuadros de grano de película -> public/tex/grano-0..7.png"""
import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R = pathlib.Path(__file__).resolve().parent.parent / 'public/tex'
for i in range(8):
    r = np.random.default_rng(900 + i)
    a = gaussian_filter(r.normal(size=(1080, 660)), .62)
    a = a / a.std() * 30 + 128
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'L').save(R / f'grano-{i}.png', optimize=True)
