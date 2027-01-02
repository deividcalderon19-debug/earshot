"""Plan de montaje. Todo lo visual está escrito en el «tiempo de referencia» (la locución con la que se animaron las tomas 3D).

Si cambia la voz, guion/tiempos.json trae otros tiempos y los dos relojes se enlazan por frase y por palabra clave:
  a_ref(t)    segundo del reel -> segundo de referencia (imagen y rótulos)
  a_reel(t)   segundo de referencia -> segundo del reel (música y efectos)
Con la locución de referencia ambas funciones devuelven el mismo valor.
"""
import json
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parent.parent; FPS = 30
TI, REF = (json.loads((R / "guion" / f).read_text()) for f in ("tiempos.json", "tiempos_referencia.json")); N = TI["cuadros"]; FIN = N / FPS; FIN_REF = REF["cuadros"] / FPS
CLAVES = {(1, "Guachimontones?"), (2, "volcán"), (3, "patio"), (3, "diez"), (5, "escalones,"), (5, "descanso"), (5, "cuatro"), (5, "huella"), (5, "poste."), (6, "casas"), (6, "personaje"), (8, "Iguana.")}


def _anclas(T):
    a = [0.0]
    for f in T["frases"]: a += [f["ini"]] + [p["ini"] for p in T["palabras"] if p["esc"] == f["esc"] and p["fr"] == f["fr"] and (p["esc"], p["p"]) in CLAVES and p["ini"] > f["ini"] + .15] + [f["fin"]]
    return np.array(a + [T["cuadros"] / FPS])


_n, _r = _anclas(TI), _anclas(REF); assert len(_n) == len(_r) and (np.diff(_n) > 0).all() and (np.diff(_r) > 0).all()
a_ref = lambda t: float(np.interp(t, _n, _r)); a_reel = lambda t: float(np.interp(t, _r, _n))

# tomas 3D: inicio en tiempo de referencia, cuadros a 30 por segundo, fundido de entrada
TOMAS = dict(mapa_a=dict(ini=6.95, n=90, fund=.35), mapa_b=dict(ini=9.35, n=120, fund=.45), grua=dict(ini=19.50, n=216, fund=.42), planta=dict(ini=26.60, n=1, fund=.15, fin=45.70),
             ascenso=dict(ini=45.55, n=216, fund=.40), corte=dict(ini=52.60, n=201, fund=.45), patio=dict(ini=90.70, n=120, fund=.50))
_igual = len(_n) == len(_r) and np.allclose(_n, _r, atol=1e-3)


def posicion(toma, t):
    """Cuadro de la toma 3D en el segundo t. Con la voz de referencia cae siempre en un cuadro entero; con otra voz admite fracciones."""
    p = min(max((t - TOMAS[toma]["ini"]) * FPS, 0), TOMAS[toma]["n"] - 1); return float(int(p + 1e-4)) if _igual else p
