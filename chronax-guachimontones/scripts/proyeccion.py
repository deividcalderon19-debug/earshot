"""Anclaje de rótulos: proyecta puntos del modelo (metros) a la pantalla con la cámara guardada por Blender en render/<toma>/camara.json."""
import json
from functools import lru_cache
import numpy as np
from plan import R, TOMAS, FPS
import geometria as E3

W, H = 1080, 1920


@lru_cache(16)
def _cam(toma): return np.array(json.loads((R / "render" / toma / "camara.json").read_text()))
@lru_cache(4)
def puntos(toma): return json.loads((R / "render" / toma / "puntos.json").read_text())


def camara(toma, t):
    """Cámara interpolada en el segundo de referencia t: posición, matriz (filas: derecha, arriba, atrás), focal en px y desplazamiento en px."""
    M = _cam(toma); p = min(max((t - TOMAS[toma]["ini"]) * FPS, 0), len(M) - 1); a = int(p); b = min(a + 1, len(M) - 1); A, B = M[a], M[b].copy()
    if A[3:7] @ B[3:7] < 0: B[3:7] *= -1
    c = A + (B - A) * (p - a); w, x, y, z = c[3:7] / np.linalg.norm(c[3:7]); m = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)], [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)], [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]])
    return c[:3], m, c[7] / 36 * H, c[8] * H, c[9] * H


def pinta(cam, P):
    """Puntos (n, 3) -> pantalla (n, 2) y profundidad (positiva delante de la cámara)."""
    o, m, f, sx, sy = cam; q = (np.atleast_2d(np.asarray(P, float)) - o) @ m.T; d = -q[:, 2]; e = f / np.where(d > .05, d, np.nan); return np.c_[W / 2 + q[:, 0] * e - sx, H / 2 - q[:, 1] * e + sy], d


_rr = np.linspace(0, E3.R_ALTAR, 120); _zz = np.array([E3.superficie(r) for r in _rr])
def corta_altar(cam, P, n=70):
    """Verdadero para los puntos que el altar tapa desde la cámara."""
    o = cam[0]; P = np.atleast_2d(np.asarray(P, float)); u = np.linspace(.02, .985, n)[:, None, None]; L = o + (P[None] - o) * u; r = np.hypot(L[..., 0], L[..., 1]); z = np.interp(r, _rr, _zz, right=-9); return (L[..., 2] < z - .12).any(0)


def circulo(r, z=0.0, n=181, a0=0.0, a1=360.0): a = np.radians(np.linspace(a0, a1, n)); return np.c_[r * np.sin(a), r * np.cos(a), np.full(n, z)]
