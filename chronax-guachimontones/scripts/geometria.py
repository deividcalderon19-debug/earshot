"""Geometría compartida por el modelo de Blender y por los rótulos del montaje.

Unidades: metros. Origen en el centro del altar, sobre el piso del patio. X = este, Y = norte.

Medidas publicadas: conjunto de 115 m, altar de 38.5 m de diámetro y 10 m de alto, diez plataformas, tres de ellas
compartidas con el Juego de Pelota 1 (Muñiz García y Sumano Ortega 2025: 11); cuerpos de 13 y 4 escalones, centros y
esquinas de las plataformas cada 18 grados (Flores Núñez 2025: 32, 38-39 y fig. 4); juego de pelota de 111 m en total y unos 90 m
de cancha interior (guía del INAH). El ancho de cada plataforma, el descanso y las alturas menores se estimaron sobre el
plano y las vistas aéreas; no son medidas de levantamiento.
"""

import math
import numpy as np

R_TOTAL, R_ALTAR, H_ALTAR = 57.5, 19.25, 10.0
N1, N2 = 13, 4; HE = H_ALTAR / (N1 + N2)                       # altura de cada escalón
BORD = .47                                                     # parte del escalón que es bordillo de piedra; el resto es talud con pasto
R_DESC, R_SUP, R_CIMA = 9.8, 6.5, 3.9                          # borde exterior del descanso, arranque y cima del cuerpo superior
R_PATIO, R_BANQ, Z_BANQ = 34.5, 39.0, .55
AZ = [54, 90, 126, 162, 198, 234, 270, 306, 342, 18]           # azimut del eje de las plataformas 1 a 10 (numeración de Flores Núñez)
COMPARTIDAS = (10, 1, 2); P_ANCHO, P_R0, P_ALTO = 16.0, 37.6, 1.95
AZ_JP = 144.6                                                  # eje del Juego de Pelota 1 (noroeste-sureste), medido en el plano
JP = dict(n=60.0, pasillo=11.0, lat=6.0, u0=-61.5, u1=49.5, cab=10.5, lat0=-43.0, lat1=31.0, ancho_cab=24.0)
_a = math.radians(AZ_JP); U = np.array([math.sin(_a), math.cos(_a)]); V = np.array([-U[1], U[0]]); V = V if V[1] > 0 else -V   # U: a lo largo; V: hacia el noreste
uv = lambda u, v, z=0.0: (u * U[0] + v * V[0], u * U[1] + v * V[1], z)
def rad(az, r, lado=0.0, z=0.0): a = math.radians(az); return (r * math.sin(a) + lado * math.cos(a), r * math.cos(a) - lado * math.sin(a), z)
P_R1 = math.sqrt(R_TOTAL ** 2 - (P_ANCHO / 2) ** 2)             # las esquinas exteriores tocan el círculo de 115 m


def escalones():
    """Radio y altura del pie de cada uno de los 17 escalones."""
    r = [R_ALTAR - i * (R_ALTAR - R_DESC) / N1 for i in range(N1)] + [R_SUP - i * (R_SUP - R_CIMA) / (N2 - 1) for i in range(N2)]
    return [(x, i * HE) for i, x in enumerate(r)]


def planta(k):
    """Esquinas de la plataforma k (1-10): interior izquierda, interior derecha, exterior derecha, exterior izquierda."""
    az = AZ[k - 1]; r1 = 48.9 if k == 1 else P_R1; w = P_ANCHO / 2
    return [rad(az, P_R0, -w), rad(az, P_R0, w), rad(az, r1, w), rad(az, r1, -w)]


def superficie(r):
    """Altura de la huella a distancia r del centro (para apoyar cámara y pasto)."""
    E = escalones()
    for i in range(len(E) - 1, -1, -1):
        if r <= E[i][0]: r2 = E[i + 1][0] if i + 1 < len(E) else 0; k = (E[i][0] - r) / max(E[i][0] - r2, 1e-6); return E[i][1] + HE * (BORD + (1 - BORD) * min(k, 1))
    return 0.0


# vista cenital: altura de la cámara sobre el centro del altar y lente con que termina la grúa (124 m de ancho en pantalla)
ALTO_CENIT, LENTE_CENIT = 184.0, 30.0
