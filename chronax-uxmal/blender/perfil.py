"""Perfil del chultún y cálculo del nivel de agua a partir del volumen.

Forma de botella según la sección de HJPD (Chultun.jpg, CC BY 3.0): plataforma, anillo, entrada con canales, cuello y cámara.
Las dimensiones son las de un ejemplar tipo cuya cámara, llena hasta el hombro, contiene 35 m³.
"""
import numpy as np

CUELLO = .29          # radio de la boca y del cuello (m)
Z_CUELLO = -1.15      # arranque del hombro
FONDO = -5.45
R_MAX = 1.93
LLENO = 35.0          # m³
ENLUCIDO = .05        # grosor del estuco


def radio(z):
    """Radio interior terminado (estuco incluido) a la altura z (negativa bajo el suelo)."""
    z = np.asarray(z, float)
    u = np.clip((Z_CUELLO - z) / 1.35, 0, 1)                       # hombro: del cuello a la cámara
    r = CUELLO + (R_MAX - CUELLO) * (1 - (1 - u) ** 2.1) ** .62
    r = r - .16 * np.clip((-3.0 - z) / 2.4, 0, 1) ** 1.6            # paredes que se cierran un poco hacia el fondo
    b = np.clip((z - FONDO) / .42, 0, 1)
    r = r * (1 - .36 * (1 - np.sqrt(1 - (1 - b) ** 2)))             # fondo redondeado
    return np.where((z > FONDO) & (z <= .6), r, 0.0)


_z = np.linspace(FONDO, 0, 4001)
_V = np.r_[0, np.cumsum((np.pi * radio(_z[1:] - .0005) ** 2) * np.diff(_z))]
volumen = lambda z: float(np.interp(z, _z, _V))                   # m³ hasta la altura z
nivel = lambda v: float(np.interp(v, _V, _z))

if __name__ == "__main__":
    print("volumen hasta el hombro", volumen(Z_CUELLO), "· nivel con 35 m³", nivel(LLENO), "· radio ahí", radio(nivel(LLENO)))
