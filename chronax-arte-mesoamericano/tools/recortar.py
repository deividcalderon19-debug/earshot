"""Recorta objetos fotografiados sobre fondo liso (GrabCut) y los guarda como PNG con alfa.

  python3 tools/recortar.py [clave ...]
"""
import pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parent.parent
F, O = R / "fuentes/fotos", R / "public/img"; O.mkdir(parents=True, exist_ok=True)
# caja aproximada del objeto (x0, y0, x1, y1 en fracción), alto final en px
OBJ = {
    "fig_d1": ((.28, .11, .72, .93), 1100), "fig_457": ((.22, .16, .78, .93), 1100), "fig_456": ((.24, .13, .74, .93), 1100),
    "fig_walters": ((.2, .12, .86, .885), 1000), "copa_cholula": ((.06, .05, .96, .965), 900),
    "disco_oro": ((.05, .02, .98, .98), 900), "bezote_oro": ((.08, .02, .95, .9), 900),
    "coatlicue": ((.03, .03, .96, .975), 1500), "plato_cholula": ((.04, .02, .96, .95), 700),
}
for k in sys.argv[1:] or OBJ:
    (x0, y0, x1, y1), alto = OBJ[k]
    im = cv2.imread(str(F / f"{k}.jpg")); e = 900 / max(im.shape[:2]); p = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
    h, w = p.shape[:2]; m = np.full((h, w), cv2.GC_BGD, np.uint8)
    r = (int(x0 * w), int(y0 * h), int((x1 - x0) * w), int((y1 - y0) * h))
    bg, fg = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(p, m, r, bg, fg, 7, cv2.GC_INIT_WITH_RECT)
    a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    if k == "copa_cholula":                                     # sombra de la vitrina a la izquierda del pie
        v = cv2.cvtColor(p, cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[:h, :w]; bx, by, bw, bh = cv2.boundingRect(a)
        a[(xx < bx + .25 * bw) & (yy > by + .40 * bh) & ((v[..., 2] < 92) | (v[..., 1] < 95))] = 0
        a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9, 9)))
    if k == "bezote_oro":                                       # oro sobre fondo oscuro: basta el tono
        v = cv2.cvtColor(p, cv2.COLOR_BGR2HSV); a = np.where((v[..., 0] > 9) & (v[..., 0] < 34) & (v[..., 1] > 70) & (v[..., 2] > 78), 255, 0).astype(np.uint8)
        a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((15, 15))), cv2.MORPH_OPEN, np.ones((7, 7)))
        n, lab, st, cen = cv2.connectedComponentsWithStats(255 - a, connectivity=4)          # reflejos quemados del engarce
        for q in range(1, n):
            if st[q, 4] < .01 * a.size and cen[q][0] > .66 * w: a[lab == q] = 255
        a[int(.86 * h):] = 0                                                                # soporte de vitrina
    n, lab, st, _ = cv2.connectedComponentsWithStats(a); g = 1 + int(np.argmax(st[1:, 4])); a = np.where(lab == g, 255, 0).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((5, 5))); a = cv2.erode(a, np.ones((3, 3)))
    A = cv2.GaussianBlur(cv2.resize(a, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6)
    ys, xs = np.where(A > 20); s = np.s_[max(0, ys.min() - 6): ys.max() + 6, max(0, xs.min() - 6): xs.max() + 6]
    out = np.dstack([im, A])[s]; f = alto / out.shape[0]
    if f < 1: out = cv2.resize(out, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(O / f"{k}.png"), out); print(k, out.shape, f"{(a > 0).mean():.2f}")
