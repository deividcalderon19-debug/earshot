"""Recorta la silueta de una fotografía de objeto (fondo de estudio) con rembg.

Uso: python tools/recortar.py <entrada> <salida.png> [max_lado=1600] [modelo=isnet-general-use]
"""
import sys
from PIL import Image, ImageFilter
from rembg import remove, new_session

src, dst = sys.argv[1], sys.argv[2]
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 1600
model = sys.argv[4] if len(sys.argv) > 4 else "isnet-general-use"
im = Image.open(src).convert("RGB")
im.thumbnail((2400, 2400), Image.LANCZOS)
out = remove(im, session=new_session(model), alpha_matting=False, post_process_mask=True)
a = out.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
out.putalpha(a)
bbox = a.point(lambda v: 255 if v > 12 else 0).getbbox()
out = out.crop(bbox)
out.thumbnail((mx, mx), Image.LANCZOS)
out.save(dst, optimize=True)
print(dst, out.size)
