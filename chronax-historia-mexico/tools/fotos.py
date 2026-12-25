"""Fotografías, códices y pinturas en movimiento: recorrido sobre la imagen con paralaje por profundidad, luz y polvo.
La imagen no se redibuja ni se colorea: sólo se desplaza cada punto según su distancia estimada.
Uso: python tools/fotos.py [parte/partes] [id …]   (planos de tipo foto en src/data/planos.json) → public/cache/<id>/"""
import json, math, os, sys, time
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parent.parent; cv2.setNumThreads(1); PLANOS = Path(os.environ.get("PLANOS", R / "public/cache"))
TINTE = {1: (1.02, 1.0, .97), 2: (1.03, 1.0, .95), 3: (1.0, 1.0, .99), 4: (1.05, 1.0, .90), 5: (.99, 1.0, 1.0), 6: (1.02, 1.0, .96)}


def abre(n):
    im = cv2.imread(str(R / f"public/img/{n}.jpg"))[..., ::-1]; f = R / f"public/prof/{n}.png"
    z = cv2.resize(cv2.imread(str(f), 0), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255 if f.exists() else np.zeros(im.shape[:2], np.float32)
    return im, z


def corre(p, solo=None, chico=1.0):
    im, z = abre(p["foto"]); H0, W0 = im.shape[:2]; w, h = (round(p["w"] * chico), round(p["h"] * chico)); n = p["n"]; e = p.get("enc") or [.5, .5, 1.0, .5, .5, 1.12]; amp = p.get("amp", .022); mono = p.get("mono"); d = PLANOS / p["id"]; d.mkdir(parents=True, exist_ok=True)
    cub = max(w / W0, h / H0)  # escala mínima que cubre el cuadro
    # reduce la imagen a la resolución útil
    esc = min(1., cub * max(e[2], e[5]) * 1.25); im = cv2.resize(im, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA) if esc < .98 else im; z = cv2.resize(z, (im.shape[1], im.shape[0])); Hh, Ww = im.shape[:2]; cub = max(w / Ww, h / Hh); im = im.astype(np.float32)
    if mono: g = im @ np.array([.3, .59, .11], np.float32); im = im * (1 - mono) + g[..., None] * np.array([1.06, .99, .86], np.float32) * mono
    r = np.random.default_rng(p.get("sem", 3)); mot = r.random((p.get("polvo", 46), 4)); X, Y = np.meshgrid(np.arange(w, dtype=np.float32) + .5 - w / 2, np.arange(h, dtype=np.float32) + .5 - h / 2); ti = np.array(TINTE[p.get("acto", 1)], np.float32); vin = 1 - p.get("vin", .34) * np.clip(np.hypot(X / w * 1.15, Y / h * 1.25) - .34, 0, 1)[..., None] ** 1.5 * 2.2; sal = []
    for k in (range(n) if solo is None else [int(q * (n - 1)) for q in solo]):
        f = d / f"{k:05d}.jpg"
        if solo is None and f.exists(): continue
        x = k / max(n - 1, 1); s = x * .6 + .4 * x * x * (3 - 2 * x); zo = math.exp(math.log(e[2]) * (1 - s) + math.log(e[5]) * s) * cub; mx, my = w / 2 / zo, h / 2 / zo
        cx = float(np.clip((e[0] + (e[3] - e[0]) * s) * Ww, mx, max(Ww - mx, mx))); cy = float(np.clip((e[1] + (e[4] - e[1]) * s) * Hh, my, max(Hh - my, my))); u = cx + X / zo; v = cy + Y / zo
        ax = amp * w / zo * (s - .5) * 2 * (1 if e[3] >= e[0] else -1); az = amp * 1.6 * (s - .5); su, sv = u, v
        for _ in range(4): zz = cv2.remap(z, su, sv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .45; su = u + zz * (ax - X / zo * az); sv = v + zz * (-Y / zo * az)
        q = cv2.remap(im, su, sv, cv2.INTER_CUBIC if zo > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        lu = np.exp(-(((X / w + .5) * .8 + (Y / h + .5) * .35 - (-.35 + 1.75 * x)) / .20) ** 2)[..., None]; q = q * ti * (1 + .13 * lu) * vin
        for a in mot:
            t = k / 30; uu = ((a[0] + .012 * t * (1 + a[2])) % 1) * w; vv = ((a[1] - .009 * t * (1 + a[3])) % 1) * h; rr = (1.3 + 5 * a[2] ** 3) * w / 1080; x0, x1, y0, y1 = max(int(uu - rr), 0), min(int(uu + rr) + 2, w), max(int(vv - rr), 0), min(int(vv + rr) + 2, h)
            if x1 > x0 and y1 > y0: m = np.clip(1 - np.hypot(X[y0:y1, x0:x1] + w / 2 - uu, Y[y0:y1, x0:x1] + h / 2 - vv) / rr, 0, 1)[..., None]; q[y0:y1, x0:x1] += m * np.array([255, 236, 200], np.float32) * (.10 + .20 * a[3] * (.5 + .5 * math.sin(t + a[0] * 40)))
        gr = np.random.default_rng(k).standard_normal((h // 2, w // 2)).astype(np.float32); q = np.clip(q + 2.6 * cv2.resize(gr, (w, h))[..., None], 0, 255).astype(np.uint8)
        if solo is not None: sal.append(q); continue
        cv2.imwrite(str(f) + ".tmp.jpg", q[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92]); os.replace(str(f) + ".tmp.jpg", f)
    return sal


if __name__ == "__main__":
    a, b = map(int, (sys.argv[1] if len(sys.argv) > 1 else "1/1").split("/")); solo = set(sys.argv[2:]); L = [p for p in json.load(open(R / "src/data/planos.json"))["planos"] if p["tipo"] == "foto" and (not solo or p["id"] in solo)]
    for i, p in enumerate(L):
        if i % b == a - 1: t = time.time(); corre(p); print(p["id"], p["n"], f"{time.time() - t:.0f}s", flush=True)
