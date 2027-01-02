"""Prepara la fotografía de Yale (1959.55.18): separa la pieza del fondo, oscurece y amplía el fondo de estudio. La pieza no se altera.

Escribe render/capas/pieza.png (BGR) y render/capas/pieza_mascara.png en un lienzo con margen; PIEZA guarda el desplazamiento.
"""
from pathlib import Path
import numpy as np, cv2
R = Path(__file__).resolve().parent.parent; D = R / "render" / "capas"; D.mkdir(parents=True, exist_ok=True)
MX, MY0, MY1 = 700, 500, 1300                                    # margen añadido a los lados, arriba y abajo

if __name__ == "__main__":
    im = cv2.imread(str(R / "fotografias" / "yale_1959-55-18.jpg")); h, w = im.shape[:2]; k = 4; p = cv2.resize(im, (w // k, h // k), interpolation=cv2.INTER_AREA)
    f = p.astype(np.float32); sat = f.max(2) - f.min(2); m = np.full(p.shape[:2], cv2.GC_PR_BGD, np.uint8); m[sat > 26] = cv2.GC_PR_FGD; m[sat > 48] = cv2.GC_FGD; m[:60] = m[-60:] = cv2.GC_BGD; m[:, :50] = m[:, -50:] = cv2.GC_BGD
    a, b = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(p, m, None, a, b, 6, cv2.GC_INIT_WITH_MASK); m = np.isin(m, (1, 3)).astype(np.uint8); n, et, st, _ = cv2.connectedComponentsWithStats(m); m = (et == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    hue = 1 - m; n, et, st, _ = cv2.connectedComponentsWithStats(hue, connectivity=4); [m.__setitem__(et == i, 1) for i in range(1, n) if st[i, 4] < 60]
    lum = f.mean(2); ref = np.median(lum[:, 50:110], 1)[:, None]; hu = ((sat < 20) & (np.abs(lum - ref) < 22) & (m > 0)).astype(np.uint8); hu[215:] = 0; n, et, st, _ = cv2.connectedComponentsWithStats(hu); [m.__setitem__(et == i, 0) for i in range(1, n) if st[i, 4] >= 25]      # hueco entre el brazo y las piernas
    g = cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); g = np.clip((cv2.GaussianBlur(g, (0, 0), 2.2) - .5) * 2.2 + .42, 0, 1)
    gu = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; box = lambda x: cv2.boxFilter(x, -1, (17, 17)); mi, mp = box(gu), box(g); va = box(gu * gu) - mi * mi; A = (box(gu * g) - mi * mp) / (va + 1e-3); B = mp - A * mi; q = np.clip(box(A) * gu + box(B), 0, 1); g = np.clip(.5 * g + .5 * q, 0, 1); g = np.clip((g - .12) / .76, 0, 1)
    # fondo sin la pieza (se rellena para poder ampliarlo) y lienzo mayor
    im = im.astype(np.float32); mk = cv2.dilate((g > .02).astype(np.uint8), np.ones((15, 15))); s = 16; fo = cv2.inpaint(cv2.resize(im, (w // s, h // s), interpolation=cv2.INTER_AREA).astype(np.uint8), cv2.resize(mk, (w // s, h // s), interpolation=cv2.INTER_NEAREST), 9, cv2.INPAINT_TELEA); fo = cv2.GaussianBlur(fo.astype(np.float32), (0, 0), 1.5)
    fo = cv2.copyMakeBorder(fo, MY0 // s, MY1 // s, MX // s, MX // s, cv2.BORDER_REPLICATE); H, W = h + MY0 + MY1, w + 2 * MX; d = np.zeros(fo.shape[:2], np.float32); d[MY0 // s:-(MY1 // s), MX // s:-(MX // s)] = 1; d = np.clip(cv2.GaussianBlur(d, (0, 0), 14), 0, 1)[..., None]; fo = fo * d + cv2.GaussianBlur(fo, (0, 0), 16) * (1 - d); fo = cv2.resize(fo, (W, H), interpolation=cv2.INTER_CUBIC)
    y = np.linspace(0, 1, H)[:, None, None]; l = fo.mean(2, keepdims=True) / 255; fo = (l ** 1.25) * np.float32([.235, .245, .275]) * 255 * (1 - .35 * np.clip((y - .62) / .38, 0, 1)); fo += np.random.default_rng(1).normal(0, 1.1, (H, W, 1))
    M = np.zeros((H, W), np.float32); M[MY0:MY0 + h, MX:MX + w] = g; C = np.zeros((H, W, 3), np.float32); C[MY0:MY0 + h, MX:MX + w] = im; o = C * M[..., None] + fo * (1 - M[..., None]); cv2.imwrite(str(D / "pieza.png"), np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3]); cv2.imwrite(str(D / "pieza_mascara.png"), (M * 255).astype(np.uint8)); ys, xs = np.where(M > .5); print("lienzo", W, H, "pieza x", xs.min(), xs.max(), "y", ys.min(), ys.max())
