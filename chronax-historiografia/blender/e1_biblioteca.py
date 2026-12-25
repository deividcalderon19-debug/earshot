"""Escena 1 · Biblioteca histórica (recreación digital, no reproduce un edificio concreto).

Tres planos sobre el mismo escenario:
  a  travelling por la nave de estanterías hacia la mesa de trabajo
  b  máquina de escribir, documentos y fotografías
  c  el libro se abre y de su interior sale una línea del tiempo

Uso: python blender/e1_biblioteca.py a|b|c [--escala 0.75] [--cuadros 0,40,90]
"""
import math
import random
import sys
from pathlib import Path

import bpy  # debe cargarse antes que bmesh
import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import *  # noqa: E402,F403
from utileria import fila_libros, hojas_sueltas, lampara, libro_suelto, maquina, mesa, pila, tintero  # noqa: E402

PLANO = sys.argv.pop(1) if len(sys.argv) > 1 and sys.argv[1] in "abc" else "a"
DUR = {"a": 3.6, "b": 2.8, "c": 5.0}[PLANO]
rng = random.Random(1990)
escena("#2A1C10", 0.18)

# ------------------------------------------------------------------ nave
ANCHO, LARGO, Y0 = 6.4, 21.0, -3.2
CEDRO = madera("#5A3017", "#22100A", "Z", 0.38)
CEDRO_H = madera("#5A3017", "#22100A", "Y", 0.38)


BAHIA, VANO = 1.5, 1.32
ALTOS = [0.42, 0.40, 0.38, 0.36, 0.34, 0.32, 0.30]
FILAS = {h: [fila_libros(VANO, h - 0.05, 0.24, 100 * i + round(h * 1000)) for i in range(4)] for h in ALTOS}


def objeto(malla, pos, rot=0.0):
    o = bpy.data.objects.new("libros", malla)
    o.location, o.rotation_euler = pos, (0, 0, rot)
    bpy.context.scene.collection.objects.link(o)


def estante(y, lado, z0, alturas, detalle=True):
    """una bahía de librero; lado = -1 (izquierda) o 1 (derecha)"""
    x = lado * ANCHO / 2
    z = z0
    for h in alturas:
        caja((0.36, VANO, 0.028), (x - lado * 0.18, y, z), CEDRO_H, 0.004, seg=1)
        rot = -math.pi / 2 if lado > 0 else math.pi / 2
        # la hilera se dibuja a lo largo de X con el lomo hacia -Y local
        px = x - lado * 0.06
        py = y + (VANO / 2 if lado > 0 else -VANO / 2)
        objeto(rng.choice(FILAS[h]), (px, py, z + 0.014), rot)
        z += h
    caja((0.40, VANO, 0.05), (x - lado * 0.18, y, z), CEDRO_H, 0.008, seg=1)
    return z


def pilastra(y, lado, z0, z1):
    x = lado * (ANCHO / 2 - 0.20)
    caja((0.44, 0.18, z1 - z0), (x, y, (z0 + z1) / 2), CEDRO, 0.012, seg=1)
    caja((0.50, 0.24, 0.10), (x - lado * 0.01, y, z0 + 0.06), CEDRO, 0.015, seg=1)
    caja((0.50, 0.24, 0.09), (x - lado * 0.01, y, z1 - 0.05), CEDRO, 0.015, seg=1)
    for dy in (-0.045, 0, 0.045):
        cilindro(0.014, z1 - z0 - 0.4, (x - lado * 0.222, y + dy, (z0 + z1) / 2), CEDRO, n=8)


N = int(LARGO // BAHIA)
Z1 = 0.14 + sum(ALTOS)
Z2 = Z1 + 0.42
for lado in (-1, 1):
    for i in range(N):
        y = Y0 + BAHIA * (i + 0.5)
        estante(y, lado, 0.14, ALTOS)
        estante(y, lado, Z2, ALTOS[1:])
        pilastra(y - BAHIA / 2, lado, 0, Z1 + 0.02)
        pilastra(y - BAHIA / 2, lado, Z2 - 0.10, Z2 + sum(ALTOS[1:]) + 0.05)
        # barandal de la galería
        for k in range(9):
            by = y - BAHIA / 2 + BAHIA * (k + 0.5) / 9
            torno([(0.018, 0), (0.022, 0.03), (0.010, 0.08), (0.021, 0.20), (0.010, 0.32), (0.022, 0.38), (0.018, 0.40)], CEDRO, (lado * (ANCHO / 2 - 0.86), by, Z1 + 0.14), 8)
    xg = lado * (ANCHO / 2 - 0.45)
    caja((0.90, LARGO, 0.12), (xg, Y0 + LARGO / 2, Z1 + 0.07), CEDRO_H, 0.02, seg=1)
    caja((0.09, LARGO, 0.05), (lado * (ANCHO / 2 - 0.86), Y0 + LARGO / 2, Z1 + 0.56), CEDRO_H, 0.015)
    caja((0.3, LARGO, 7.4), (lado * (ANCHO / 2 + 0.14), Y0 + LARGO / 2, 3.7), yeso("#9C835C", "#5E4A31"), 0)
    caja((0.36, LARGO, 0.16), (lado * (ANCHO / 2 - 0.17), Y0 + LARGO / 2, Z2 + sum(ALTOS[1:]) + 0.10), CEDRO_H, 0.03, seg=2)

# piso de barro, bóveda con arcos fajones y muro del fondo
piso = Mat("piso")
v = piso.coord("Object", (1, 1, 1))
lad = piso.nodo("ShaderNodeTexBrick", offset=0.5, e={"Scale": 1.0, "Mortar Size": 0.012, "Brick Width": 0.36, "Row Height": 0.36, "Color1": hexa("#5B2C1A"), "Color2": hexa("#431F13"), "Mortar": hexa("#1C120C")})
piso.une(v, lad.inputs["Vector"])
rr = piso.ruido(5, 6, v)
mx = piso.nodo("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", e={"Factor": 0.6})
piso.une(lad.outputs["Color"], mx.inputs[6]); piso.une(rr.outputs["Fac"], mx.inputs[7])
piso.une(mx.outputs[2], piso.b.inputs["Base Color"])
piso.pon(rug=0.32, capa=0.25)
caja((ANCHO, LARGO, 0.1), (0, Y0 + LARGO / 2, -0.05), piso.m, 0)

R = ANCHO / 2
ZB = 6.1
bm = bmesh.new()
filas = []
for y in (Y0, Y0 + LARGO):
    filas.append([bm.verts.new((-R * math.cos(math.pi * i / 24), y, ZB + 0.72 * R * math.sin(math.pi * i / 24))) for i in range(25)])
for i in range(24):
    bm.faces.new((filas[0][i], filas[0][i + 1], filas[1][i + 1], filas[1][i]))
from comun import _obj  # noqa: E402
_obj("boveda", bm, yeso("#A98F68", "#6A5538", 0.6), suaviza=True)
for i in range(0, N + 1, 2):
    y = Y0 + BAHIA * i
    tubo([(-(R - 0.04) * math.cos(math.pi * k / 24), y, ZB + 0.72 * (R - 0.04) * math.sin(math.pi * k / 24)) for k in range(25)], 0.09, yeso("#C2A878", "#86704C"))

YF = Y0 + LARGO
muro = yeso("#A09684", "#6C6254")
# muro del fondo con ventanal
for x in (-2.28, 2.28):
    caja((2.1, 0.3, 9), (x, YF, 4.5), muro, 0)
caja((2.8, 0.29, 1.5), (0, YF, 0.75), muro, 0)
caja((2.8, 0.29, 3.6), (0, YF, 7.62), muro, 0)
ar = arco(2.3, 4.4, 24)[1:-1]
extruye([(-1.36, ar[0][1]), *ar, (1.36, ar[-1][1]), (1.36, 4.6), (-1.36, 4.6)], 0.2, muro, (0, YF - 0.04, 1.5))
tubo([(x, YF - 0.12, z + 1.5) for x, z in arco(2.3, 4.4, 24)], 0.09, yeso("#C2A878", "#86704C"))
luz = liso("#FFE3B0", brillo=7.0)
caja((2.6, 0.02, 4.6), (0, YF + 0.25, 3.7), luz, 0)
for k in (-0.74, 0, 0.74):
    caja((0.05, 0.06, 4.4), (k, YF + 0.05, 3.65), CEDRO, 0)
for k in range(1, 6):
    caja((2.4, 0.06, 0.04), (0, YF + 0.05, 1.5 + k * 0.74), CEDRO, 0)

# escalera de mano
esc = vacio((-ANCHO / 2 + 0.62, 4.6, 0), (0, 0.17, 0))
for dy in (-0.23, 0.23):
    caja((0.05, 0.035, 3.0), (0, dy, 1.5), CEDRO, 0.006, padre=esc)
for k in range(9):
    caja((0.045, 0.46, 0.022), (0, 0, 0.28 + k * 0.31), CEDRO, 0.004, padre=esc)

# mesas de lectura al fondo
for y in (5.2, 9.4):
    caja((1.5, 2.8, 0.06), (0, y, 0.78), CEDRO_H, 0.012)
    for sx in (-0.62, 0.62):
        for sy in (-1.25, 1.25):
            caja((0.08, 0.08, 0.76), (sx, y + sy, 0.38), CEDRO, 0.01)
    pila((rng.uniform(-0.4, 0.4), y - 0.6, 0.81), 5, rng)
    pila((rng.uniform(-0.4, 0.4), y + 0.5, 0.81), 3, rng)
    lampara((0, y, 0.81), 0.8)

# ------------------------------------------------------------------ mesa de trabajo
mesa(1.9, 0.98)
Z = 0.80
mq = maquina((-0.44, 0.17, Z), 0.42)
lampara((0.60, 0.29, Z), 1.0)
pila((0.42, 0.02 + 0.36, Z), 0, rng)
pila((0.80, 0.05, Z), 5, rng)
tintero((0.36, 0.22, Z))
hojas_sueltas(Z)

# ------------------------------------------------------------------ libro que se abre
W, H, T = 0.205, 0.285, 0.050  # hoja, alto y grueso
LIB = vacio((0.10, -0.17, Z), (0, 0, math.radians(-3)))
TAPA = cuero("#5A1712", 0.42)
LAMINA_IZQ = imagen(IMG / "disturnell_pagina.jpg", 0.85) if (IMG / "disturnell_pagina.jpg").exists() else papel()
PAG = papel()
ORO = laton("#D8A748", 0.3)

tapa_d = caja((W + 0.012, H + 0.014, 0.005), (0, 0, 0), TAPA, 0.002, padre=LIB)
tapa_i = caja((W + 0.012, H + 0.014, 0.005), (0, 0, 0), TAPA, 0.002, padre=LIB)
for k in ((W + 0.012) / 2 - 0.016, -(W + 0.012) / 2 + 0.016):
    caja((0.0016, H - 0.022, 0.0012), (k, 0, 0.0027), ORO, 0, padre=tapa_i)
for k in ((H + 0.014) / 2 - 0.016, -(H + 0.014) / 2 + 0.016):
    caja((W - 0.022, 0.0016, 0.0012), (0, k, 0.0027), ORO, 0, padre=tapa_i)
texto("HISTORIA", 0.030, ORO, (0, 0.050, 0.0028), padre=tapa_i, prof=0.0006)
texto("DE MÉXICO", 0.024, ORO, (0, 0.018, 0.0028), padre=tapa_i, prof=0.0006)
lom = cilindro(T / 2 + 0.004, H + 0.014, (0, 0, 0), TAPA, n=24, rot=(math.pi / 2, 0, 0), padre=LIB)

NS = 18
from comun import _obj as nuevo  # noqa: E402


def malla_bloque(nombre, mat, uv_izq=False):
    """bloque de hojas o lámina: malla fija cuyos vértices se recalculan en cada cuadro"""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    fil = []
    for capa in (0, 1):  # 0 arriba, 1 abajo
        fil.append([[bm.verts.new((i / NS, (j - 0.5), -capa * 0.01)) for i in range(NS + 1)] for j in (0, 1)])
    for i in range(NS):
        f = bm.faces.new((fil[0][0][i], fil[0][0][i + 1], fil[0][1][i + 1], fil[0][1][i]))
        f.material_index = 0
        for l, (a, b) in zip(f.loops, ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))):
            l[uv].uv = ((1 - a / NS) if uv_izq else a / NS, b)
        f.smooth = True
        f = bm.faces.new((fil[1][0][i], fil[1][1][i], fil[1][1][i + 1], fil[1][0][i + 1])); f.material_index = 1
        for j in (0, 1):
            q = (fil[0][j][i], fil[1][j][i], fil[1][j][i + 1], fil[0][j][i + 1])
            f = bm.faces.new(q if j == 0 else q[::-1]); f.material_index = 1
    f = bm.faces.new((fil[0][0][NS], fil[1][0][NS], fil[1][1][NS], fil[0][1][NS])); f.material_index = 1
    return nuevo(nombre, bm, [mat, canto()], padre=LIB)


def forma(o, arriba, abajo):
    """coloca los vértices según dos curvas de sección [(x, z)] de NS+1 puntos"""
    co = []
    for curva in (arriba, abajo):
        for y in (-H / 2, H / 2):
            for x, z in curva:
                co += [x, y, z]
    o.data.vertices.foreach_set("co", co)
    o.data.update()


der = malla_bloque("der", PAG)
izq = malla_bloque("izq", PAG, True)
SUELTAS = [malla_bloque(f"suelta{k}", PAG) for k in range(7)]
TXT_D = imagen(IMG / "pagina_texto.jpg", 0.88) if (IMG / "pagina_texto.jpg").exists() else PAG
der.data.materials[0] = TXT_D
izq.data.materials[0] = LAMINA_IZQ


def seccion(esp, lado, alza=0.0):
    """hoja en reposo sobre un bloque de grosor `esp`: sube desde el lomo y se aplana"""
    p = []
    for i in range(NS + 1):
        s = i / NS
        z = 0.004 + esp * (1 - math.exp(-s / 0.055)) + 0.004 * math.sin(math.pi * s) + alza * s
        p.append((lado * W * (s - 0.02 * math.sin(math.pi * s)), z))
    return p


def vuelo(u, z0):
    """hoja que gira alrededor del lomo; la punta va retrasada respecto de la base"""
    p, x, z = [], 0.0, z0
    for i in range(NS + 1):
        p.append((x, z))
        s = i / NS
        a = math.pi * clamp(u) - 0.95 * math.sin(math.pi * clamp(u)) * (s - 0.25)
        a = clamp(a, 0.02, math.pi - 0.02)
        x += math.cos(a) * W / NS
        z += math.sin(a) * W / NS
    return p


def abre(t, t0=0.35):
    """t0: instante en que la tapa empieza a girar"""
    u = tramo(t, t0, t0 + 1.35)              # tapa
    p = 0.5 * tramo(t, t0 + 0.45, t0 + 2.1)  # fracción de hojas ya vueltas
    td, ti = T * (1 - p), T * p
    tapa_d.location = ((W + 0.012) / 2, 0, 0.0025)
    # la tapa gira sobre el canto superior del lomo, que baja conforme se abre
    zt = mezcla(T + 0.0075, 0.0025, tramo(t, t0 + 0.2, t0 + 1.35))
    a = math.pi * u
    tapa_i.location = (math.cos(a) * (W + 0.012) / 2, 0, zt + math.sin(a) * (W + 0.012) / 2)
    tapa_i.rotation_euler = (0, -a, 0)
    k = 1 - tramo(t, t0, t0 + 1.0)
    lom.scale = (0.30, max(0.12, 0.5 + 0.5 * k), 1)
    lom.location = (-0.004, 0, max(0.006, zt / 2 * k + 0.003))
    forma(der, seccion(td, 1), [(x, 0.004) for x, _ in seccion(td, 1)])
    forma(izq, seccion(max(ti, 1e-4), -1), [(x, 0.0035) for x, _ in seccion(max(ti, 1e-4), -1)])
    izq.hide_render = p < 0.004
    for j, o in enumerate(SUELTAS):
        w = tramo(t, t0 + 0.42 + j * 0.17, t0 + 1.35 + j * 0.17)
        o.hide_render = w <= 0.001 or w >= 0.999
        if not o.hide_render:
            c = vuelo(w, 0.006 + 0.6 * T * (1 - w * 0.4))
            forma(o, c, [(x + 0.0004, z - 0.0004) for x, z in c])


# ------------------------------------------------------------------ línea del tiempo
HITOS = [("1836", "Mora", "mora"), ("1849", "Alamán", "alaman"), ("1902", "Sierra", "sierra"), ("1911", "Revolución", "juarez"), ("1940", "Exilio", "exilio"), ("1968", "Movimiento estudiantil", "m68")]
LUZ_ORO = liso("#F2B24A", brillo=5.0)
HILO = liso("#FFC566", brillo=9.0)
BASE = LIB.location + Vector((0, 0.0, 0.03))


def curva(s):
    """trayectoria: nace en el pliegue del libro y asciende en ondas cada vez más amplias"""
    return Vector((0.115 * math.sin(s * 9.4) * min(1, s * 4), 0.05 * math.sin(s * 6.1 + 0.6) * min(1, s * 3) + 0.10 * s, 0.02 + 1.18 * s))


PASOS = 220
cu = bpy.data.curves.new("linea", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.0022
sp = cu.splines.new("POLY")
sp.points.add(PASOS)
for i, q in enumerate(sp.points):
    q.co = (*(BASE + curva(i / PASOS)), 1)
cu.materials.append(HILO)
linea = bpy.data.objects.new("linea", cu)
bpy.context.scene.collection.objects.link(linea)
punta = esfera(0.008, BASE, liso("#FFE0A0", brillo=30.0))
luz_punta = punto(BASE, 0.0, 0.04, "#FFB84E")

TARJ = []
for k, (anio, nombre, img) in enumerate(HITOS):
    s = 0.15 + k * 0.152
    lado = 1 if curva(s).x < 0 else -1
    g = vacio()
    ruta = IMG / f"tarjeta_{img}.jpg"
    foto = imagen(ruta, 0.5, 0.35) if ruta.exists() else papel()
    w, h = 0.118, 0.148
    cx = lado * (w / 2 + 0.035)
    marco = caja((w + 0.012, 0.004, h + 0.012), (cx, 0.0035, 0), papel("#F0E4C8", "#D9C59A"), 0.001, padre=g)
    hoja(w, h, foto, (cx, 0.0, 0), (math.pi / 2, 0, 0), g, n=1)
    tubo([(0, 0, 0), (lado * 0.032, 0, 0)], 0.0012, LUZ_ORO, padre=g)
    esfera(0.0065, (0, 0, 0), LUZ_ORO, g)
    texto(anio, 0.052, LUZ_ORO, (-lado * 0.022, 0.0, 0.0), (math.pi / 2, 0, 0), g, prof=0.0022, alinea="RIGHT" if lado > 0 else "LEFT")
    TARJ.append((g, s, lado))
for i in range(1, 60):
    s = i / 60
    c = curva(s)
    esfera(0.0021, BASE + c, LUZ_ORO, sub=1) if i % 1 == 0 and s > 0.05 else None
MARCAS = [o for o in bpy.context.scene.collection.objects if o.name.startswith("esfera") and o.parent is None and o is not punta]


def brota(t, t0):
    s = 0.98 * tramo(t, t0, t0 + 2.6, lambda x: suave(x) * 0.55 + clamp(x) * 0.45)
    cu.bevel_factor_end = max(0.0001, s)
    linea.hide_render = s <= 0.002
    p = BASE + curva(s)
    punta.location = p
    luz_punta.location = p
    punta.hide_render = s <= 0.002
    luz_punta.data.energy = 1.6 * min(1, s * 12)
    for o in MARCAS:
        o.hide_render = (o.location.z - BASE.z - 0.02) / 1.18 > s
    for g, sk, lado in TARJ:
        u = tramo(t, t0 + 2.6 * sk * 0.92, t0 + 2.6 * sk * 0.92 + 0.6, lambda x: sale(x, 4))
        g.location = BASE + curva(sk)
        g.scale = (max(1e-3, u),) * 3
        g.rotation_euler = (0, 0, lado * (1 - u) * 1.6 + 0.10 * lado * math.sin(t * 0.8 + sk * 5))
        for h in [g, *g.children]:
            h.hide_render = u <= 0.002


# ------------------------------------------------------------------ luces
area((0, YF - 0.6, 4.2), (0, 0, 0.6), 1100, 2.2, "#FFE0AE", 4.0)
for i, y in enumerate((1.5, 7.0, 12.5)):
    area((-2.6, y, 6.7), (1.2, y - 0.6, 0.5), 260, 0.8, "#FFD79C", 1.4)
area((1.9, -2.6, 2.7), (0, 0.1, 0.8), 34, 0.9, "#FFCB8C")
area((-2.2, -1.6, 2.2), (0, 0.1, 0.9), 12, 0.9, "#C9D3E6")
for x, y in ((-0.3, 9), (0.5, 12.5)):
    haz((x - 0.3, YF - 0.3, 4.9), (x * 2.2, y - 9.0, 0.4), 0.55, 1.5, 0.16)
flota = polvo(90, (-1.0, -1.2, 0.8), (1.0, 4.0, 2.4), 0.0013, 1.5)

cam = Camara(32)
ES_C = PLANO == "c"
if not ES_C:
    for o in (linea, punta, luz_punta, *MARCAS):
        o.hide_render = True
    for g, *_ in TARJ:
        for h in [g, *g.children]:
            h.hide_render = True


def anima(t):
    flota(t)
    r = respiro(t)
    if PLANO == "a":
        abre(0.0, 99)
        u = clamp(t / DUR)
        w = 0.35 * suave(u) + 0.65 * sale(u, 2)
        pos = mezcla((0.55, -3.0, 2.55), (0.12, -1.42, 1.52), w)
        mira = mezcla((0.0, 5.0, 2.55), (0.02, 1.2, 1.02), w)
        cam.pon(pos + r, mira, foco=(0, mezcla(3.5, 0.0, w), 1), f=mezcla(5.6, 2.8, w), lente=mezcla(22, 27, w))
    elif PLANO == "b":
        abre(0.0, 99)
        u = clamp(t / DUR)
        w = 0.5 * suave(u) + 0.5 * u
        pos = mezcla((-0.98, -0.72, 1.17), (-0.30, -0.80, 1.20), w)
        mira = mezcla((-0.42, 0.12, 0.93), (-0.12, 0.02, 0.86), w)
        foco = mezcla((-0.44, 0.10, 0.95), (-0.20, -0.18, 0.81), suave((u - 0.45) / 0.4))
        cam.pon(pos + r * 0.6, mira, foco=foco, f=2.2, lente=40)
        mq(t)
    else:
        abre(t, 0.15)
        brota(t, 1.55)
        w1, w2 = tramo(t, 0.0, 1.9), tramo(t, 1.5, DUR + 0.2)
        pos = mezcla(mezcla((0.42, -0.86, 1.42), (0.16, -0.86, 1.36), w1), (0.10, -1.50, 1.48), w2)
        mira = mezcla(mezcla((0.10, -0.14, 0.86), (0.10, -0.15, 0.88), w1), (0.10, 0.0, 1.38), w2)
        foco = mezcla(LIB.location + Vector((0, 0, 0.04)), BASE + curva(0.5), w2)
        cam.pon(pos + r, mira, foco=foco, f=mezcla(2.4, 3.6, w2), lente=mezcla(38, 34, w2))


corre(f"e1{PLANO}", DUR, anima, muestras=26, exposicion=0.55)
