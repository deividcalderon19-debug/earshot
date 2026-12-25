"""Escena 4 · Escritorio académico de mediados del siglo XX (recreación digital).

La cámara parte del fichero y termina sobre cuatro fichas bibliográficas: Gaos, Miranda, O'Gorman y Zavala.
Uso: python blender/e4_escritorio.py [--escala 0.67] [--paso 2] [--cuadros 0,40,89]
"""
import math
import random
import sys
from pathlib import Path

import bpy  # debe cargarse antes que bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import *  # noqa: E402,F403
from utileria import fila_libros, foto_papel, lampara, libro_suelto, maquina, mesa, pila  # noqa: E402

DUR = 3.2
rng = random.Random(1947)
escena("#1C140D", 0.20)
NOGAL = madera("#5E3A20", "#23120A", "X", 0.4)
NOGAL_V = madera("#5E3A20", "#23120A", "Z", 0.4)

# ------------------------------------------------------------------ cuarto
muro = yeso("#8F8064", "#5F523C")
caja((6, 0.2, 4), (0, 2.3, 2.0), muro, 0)
caja((0.2, 6, 4), (-2.6, 0, 2.0), muro, 0)
caja((6, 6, 0.1), (0, 0, -0.05), madera("#4A2B18", "#1D0F08", "Y", 0.35, 0.6), 0)
# librero del fondo
VANO, ALT = 1.05, [0.40, 0.36, 0.34, 0.33, 0.33, 0.33, 0.33]
FILAS = {h: [fila_libros(VANO, h - 0.05, 0.22, 70 * i + round(h * 1000)) for i in range(2)] for h in sorted(set(ALT))}
for b in range(-2, 3):
    x0 = b * (VANO + 0.06) + 0.1
    caja((0.05, 0.32, 2.62), (x0 - VANO / 2 - 0.03, 2.04, 1.31), NOGAL_V, 0.006)
    z = 0.10
    for h in ALT:
        caja((VANO + 0.02, 0.30, 0.026), (x0, 2.05, z), NOGAL, 0.003, seg=1)
        o = bpy.data.objects.new("libros", rng.choice(FILAS[h]))
        o.location = (x0 - VANO / 2, 2.17, z + 0.013)
        bpy.context.scene.collection.objects.link(o)
        z += h
    caja((VANO + 0.08, 0.34, 0.05), (x0, 2.04, z), NOGAL, 0.008)

# ------------------------------------------------------------------ mesa
mesa(1.8, 0.95)
Z = 0.80
mq = maquina((-0.52, 0.20, Z), 0.38)
lampara((0.60, 0.24, Z), 1.0)
pila((0.78, -0.02, Z), 4, rng, 0.25)
pila((0.33, 0.33, Z), 3, rng, -0.2)


def fichero(pos, giro):
    """cajón de madera con fichas y separadores"""
    e = vacio(pos, (0, 0, giro))
    w, d, h, g = 0.158, 0.36, 0.085, 0.009
    caja((w, d, g), (0, 0, g / 2), NOGAL, 0.002, padre=e)
    for s in (-1, 1):
        caja((g, d, h), (s * (w - g) / 2, 0, h / 2), NOGAL_V, 0.002, padre=e)
        caja((w - 2 * g, g, h if s < 0 else h * 1.15), (0, s * (d - g) / 2, (h if s < 0 else h * 1.15) / 2), NOGAL, 0.002, padre=e)
    L = laton("#B98A3C", 0.25)
    # tirador y portaetiqueta
    caja((0.060, 0.003, 0.026), (0, -d / 2 - 0.0015, h * 0.66), L, 0.001, padre=e)
    caja((0.052, 0.0032, 0.019), (0, -d / 2 - 0.0022, h * 0.66), papel("#F2E6C8", "#DCC79A"), 0, padre=e)
    texto("HISTORIA", 0.0092, liso("#2A1A10", 0.8), (0, -d / 2 - 0.0042, h * 0.66 - 0.003), (math.pi / 2, 0, 0), e, prof=0.0001)
    torno([(0, 0.020), (0.007, 0.019), (0.009, 0.013), (0.005, 0.006), (0.006, 0)], L, (0, -d / 2 - 0.001, h * 0.28), 20, (math.pi / 2, 0, 0), e)
    P = [papel("#F0E4C6", "#D8C294", 1.0), papel("#EADBB8", "#CDB484", 1.3), papel("#F4EBD4", "#DECBA2", 0.8)]
    tab = [liso("#8A2B22", 0.7), liso("#B98436", 0.7), liso("#5B6B58", 0.7)]
    y = -d / 2 + 0.018
    k = 0
    while y < d / 2 - 0.05:
        inc = 0.16 + 0.05 * math.sin(k * 0.7) + rng.uniform(-0.02, 0.02)
        sep = k % 17 == 8
        hh = 0.080 if not sep else 0.088
        o = caja((0.127, 0.0008, hh), (rng.uniform(-0.002, 0.002), y, g + hh / 2 + rng.uniform(0, 0.002)), rng.choice(P), 0, (-inc, 0, 0), e)
        if sep:
            tx = [-0.04, 0.0, 0.04][(k // 17) % 3]
            caja((0.034, 0.0012, 0.014), (tx, y + 0.013, g + hh + 0.004), tab[(k // 17) % 3], 0.0004, (-inc, 0, 0), e)
        y += rng.uniform(0.0016, 0.0030) + (0.012 if k in (30, 31, 62) else 0)
        k += 1
    return e


fichero((-0.12, 0.10, Z), 0.16)

# manuscrito, hojas y fotografías
foto_papel("hoja_mecanografiada.jpg", 0.21, (-0.50, -0.22, Z + 0.001), 0.16, 0.0, 0.004, 0.85)
foto_papel("hoja_mecanografiada.jpg", 0.21, (-0.47, -0.25, Z + 0.004), 0.05, 0.0, 0.005, 0.85)
foto_papel("carta_exilio.jpg", 0.20, (0.50, -0.27, Z + 0.001), -0.22, 0.0, 0.004, 0.85)

# fichas de los cuatro historiadores
for i, (k, x, y, g) in enumerate((("gaos", 0.055, -0.170, 0.10), ("miranda", 0.215, -0.185, -0.07), ("ogorman", 0.045, -0.285, -0.05), ("zavala", 0.212, -0.300, 0.09))):
    foto_papel(f"ficha_{k}.jpg", 0.150, (x, y, Z + 0.0015 + 0.0016 * i), g, 0.0, 0.0025, 0.7)

# anteojos y pluma
A = liso("#1B120C", 0.25, capa=0.7)
an = vacio((-0.235, -0.245, Z + 0.013), (0, 0, 0.5))
for s in (-1, 1):
    tubo([(s * 0.032 + 0.024 * math.cos(a), 0.021 * math.sin(a) * 0.9, 0.004 * math.cos(a)) for a in (2 * math.pi * i / 36 for i in range(36))], 0.0021, A, padre=an, cerrado=True)
    tubo([(s * 0.056, 0.004, 0.002), (s * 0.060, 0.03, 0.002), (s * 0.050, 0.12, -0.006), (s * 0.046, 0.135, -0.011)], 0.0019, A, padre=an)
tubo([(-0.009, 0.004, 0.0), (0, 0.009, 0.002), (0.009, 0.004, 0.0)], 0.0019, A, padre=an)
pl = vacio((0.355, -0.235, Z + 0.006), (0, math.pi / 2, 2.0))
torno([(0, -0.070), (0.0012, -0.066), (0.0042, -0.048), (0.0052, -0.020), (0.0052, 0.045), (0.0036, 0.064), (0, 0.066)], liso("#3A0F0C", 0.2, capa=0.8), padre=pl)
torno([(0.0055, -0.004), (0.0057, -0.003), (0.0057, 0.001), (0.0055, 0.002)], laton("#D0A048", 0.2), padre=pl)

# ------------------------------------------------------------------ luces
area((-2.3, -0.7, 2.1), (0.1, -0.1, 0.8), 95, 0.9, "#FFDDA6", 1.3)
area((1.8, -1.7, 2.0), (0, 0, 0.9), 14, 1.0, "#C6D2E8")
area((0.3, 1.2, 2.7), (0.2, 2.1, 1.2), 26, 1.6, "#FFC98A", 0.4)
flota = polvo(50, (-0.8, -0.7, 0.9), (0.8, 0.9, 1.5), 0.0009, 1.2)
cam = Camara(40)


def anima(t):
    flota(t)
    mq(t)
    u = clamp(t / DUR)
    w = 0.45 * u + 0.55 * suave(u)
    pos = mezcla((-0.50, -0.60, 1.07), (0.135, -0.56, 1.50), w)
    mira = mezcla((-0.06, 0.18, 0.88), (0.132, -0.205, 0.80), w)
    foco = mezcla((-0.13, 0.02, 0.88), (0.13, -0.23, 0.80), suave((u - 0.25) / 0.5))
    cam.pon(pos + respiro(t) * 0.7, mira, foco=foco, f=mezcla(2.0, 9.0, w), lente=mezcla(40, 44, w))


corre("e4", DUR, anima, muestras=26, exposicion=0.85)
