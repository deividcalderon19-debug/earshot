"""Lectura de tomas 3D. Las de cámara lenta se renderizan a 15 cuadros por segundo; los intermedios se obtienen por flujo óptico."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2

R = Path(__file__).resolve().parent.parent; W, H = 1080, 1920; cv2.setNumThreads(1)


@lru_cache(64)
def indice(toma): return sorted(int(f.stem) for f in (R / "render" / toma).glob("[0-9][0-9][0-9][0-9].png"))


@lru_cache(64)
def marcas(toma): f = R / "render" / toma / "marcas.json"; return json.loads(f.read_text()) if f.exists() else []


@lru_cache(6)
def _lee(toma, i): return cv2.imread(str(R / "render" / toma / f"{i:04d}.png")).astype(np.float32) / 255


@lru_cache(4)
def _flujo(toma, a, b):
    g = [cv2.cvtColor((cv2.resize(_lee(toma, k), (W // 2, H // 2), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for k in (a, b)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = _lee(toma, a).shape[:2]; f = w / (W // 2)
    return [cv2.resize(d.calc(g[x], g[1 - x], None), (w, h), interpolation=cv2.INTER_LINEAR) * f for x in (0, 1)]


def cuadro(toma, p, real=False):
    """Imagen de la toma en la posición p (cuadros a 30 fps, admite fracciones), a 1080 x 1920. Con real, usa el cuadro calculado cuando no falta ninguno."""
    I = indice(toma)
    if not I: return np.full((H, W, 3), .12, np.float32)
    p = min(max(p, I[0]), I[-1]); a = max(i for i in I if i <= p); b = min(i for i in I if i >= p)
    if real and b - a == 1: o = _lee(toma, a)
    elif b == a or b - a > 4: o = _lee(toma, a if p - a <= b - p else b)
    elif p - a < .02: o = _lee(toma, a)
    else:
        u = (p - a) / (b - a); A, B = _lee(toma, a), _lee(toma, b); F, G = _flujo(toma, a, b); h, w = A.shape[:2]; x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        P = ((A, x - F[..., 0] * u, y - F[..., 1] * u, 1 - u), (B, x - G[..., 0] * (1 - u), y - G[..., 1] * (1 - u), u)); o = 0; s = 0
        for im, mx, my, k in P:                                              # donde un cuadro se sale del borde, manda el otro
            v = np.clip(np.minimum(np.minimum(mx, w - 1 - mx), np.minimum(my, h - 1 - my)) * .25 + 1, 1e-3, 1)[..., None] * k; o = o + cv2.remap(im, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * v; s = s + v
        o = o / s
    if o.shape[1] != W: o = cv2.resize(o, (W, H), interpolation=cv2.INTER_LANCZOS4); q = cv2.GaussianBlur(o, (0, 0), 1.4); o = o + (o - q) * .55
    return np.clip(o, 0, 1)


def marca(toma, p, k):
    M = marcas(toma)
    if not M: return None
    p = min(max(p, 0), len(M) - 1); a = int(p); b = min(a + 1, len(M) - 1); u = p - a; A, B = M[a].get(k), M[b].get(k)
    if A is None or B is None: return None
    return A * (1 - u) + B * u if np.isscalar(A) else [x * (1 - u) + y * u for x, y in zip(A, B)]
