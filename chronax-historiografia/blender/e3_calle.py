"""Escena 3 · Calle de una ciudad mexicana hacia 1905 (recreación digital; no reproduce una calle concreta).

Fachadas porfirianas con mansardas, faroles, alambrado del tranvía eléctrico, tranvía, coches de caballos y peatones.
Uso: python blender/e3_calle.py [--escala 0.67] [--paso 2] [--cuadros 0,40,89]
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
from comun import _obj  # noqa: E402

DUR = 3.6
rng = random.Random(1905)
escena("#E8CDA2", 1.0)

PIEDRA = [yeso("#CDB894", "#96825F", 0.5, 0.9, 0.25), yeso("#BFA27C", "#86694A", 0.5, 0.9, 0.25), yeso("#D6C6A6", "#A08D6C", 0.5, 0.9, 0.25), yeso("#B98F6B", "#7C5539", 0.5, 0.9, 0.25)]
CANT = yeso("#DCCDB0", "#AC9A78", 0.8, 0.85, 0.2)
PIZ = Mat("pizarra")
v = PIZ.coord("Object")
la = PIZ.nodo("ShaderNodeTexBrick", offset=0.5, e={"Scale": 1.0, "Mortar Size": 0.012, "Brick Width": 0.30, "Row Height": 0.16, "Color1": hexa("#4A4640"), "Color2": hexa("#38342F"), "Mortar": hexa("#1E1B18")})
PIZ.une(v, la.inputs["Vector"]); PIZ.une(la.outputs["Color"], PIZ.b.inputs["Base Color"])
PIZ.pon(rug=0.45)
HIERRO = liso("#17130F", 0.45)
VIDRIO = liso("#1C1A18", 0.08, 0.0, 0.0, 0.8)
MAD = madera("#54341F", "#24130B", "Z", 0.5)
TELA = [liso("#8E3B2C", 0.85), liso("#B79A6A", 0.85), liso("#4D5A48", 0.85)]


# ------------------------------------------------------------------ piezas repetidas (mallas compartidas)
def ventana(alto, ancho=1.05, balcon=True, fronton=0):
    """vano con marco de cantera, vidrio, hojas de madera y balcón de hierro; se dibuja mirando a -Y"""
    g = []
    g.append(caja((ancho, 0.05, alto), (0, 0.10, alto / 2), VIDRIO, 0))
    for s in (-1, 1):
        g.append(caja((0.16, 0.16, alto + 0.05), (s * (ancho / 2 + 0.07), -0.02, alto / 2), CANT, 0.02, seg=1))
        g.append(caja((0.05, 0.05, alto), (s * (ancho / 2 - 0.03), 0.05, alto / 2), MAD, 0))
    g.append(caja((0.05, 0.05, alto), (0, 0.05, alto / 2), MAD, 0))
    for k in (0.33, 0.66, 0.97):
        g.append(caja((ancho, 0.045, 0.045), (0, 0.05, alto * k), MAD, 0))
    g.append(caja((ancho + 0.42, 0.24, 0.13), (0, -0.05, alto + 0.12), CANT, 0.025, seg=1))
    if fronton == 1:
        g.append(extruye([(-ancho / 2 - 0.24, 0), (ancho / 2 + 0.24, 0), (0, 0.40)], 0.22, CANT, (0, -0.05, alto + 0.19), bisel=0.015))
    elif fronton == 2:
        r = ancho / 2 + 0.24
        g.append(extruye([(-r, 0)] + [(-r * math.cos(math.pi * i / 12), 0.38 * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(r, 0)], 0.22, CANT, (0, -0.05, alto + 0.19), bisel=0.015))
    if balcon:
        g.append(caja((ancho + 0.55, 0.62, 0.12), (0, -0.30, -0.06), CANT, 0.03, seg=1))
        w = ancho + 0.45
        for z in (0.06, 0.92):
            tubo([(-w / 2, 0.0, z), (-w / 2, -0.55, z), (w / 2, -0.55, z), (w / 2, 0.0, z)], 0.016, HIERRO, res=1)
            g.append(bpy.context.scene.collection.objects[-1])
        for i in range(17):
            g.append(cilindro(0.008, 0.88, (-w / 2 + w * i / 16, -0.55, 0.49), HIERRO, n=5))
        for i in range(1, 6):
            for s in (-1, 1):
                g.append(cilindro(0.008, 0.88, (s * w / 2, -0.55 * i / 6, 0.49), HIERRO, n=5))
        for i in range(8):
            c = (-w / 2 + w * (i + 0.5) / 8, -0.555, 0.52)
            tubo([(c[0] + 0.05 * math.cos(a), c[1], c[2] + 0.12 * math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(12))], 0.007, HIERRO, cerrado=True, res=1)
            g.append(bpy.context.scene.collection.objects[-1])
    return une(g, "ventana")


def une(objs, nombre):
    """funde varios objetos en una sola malla para poder repetirla sin costo"""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    bm = bmesh.new()
    mats, col = [], bpy.context.scene.collection
    for o in objs:
        me = o.evaluated_get(dg).to_mesh()
        mapa = []
        for m in o.data.materials:
            if m not in mats:
                mats.append(m)
            mapa.append(mats.index(m))
        n0 = len(bm.faces)
        t = bmesh.new(); t.from_mesh(me); t.transform(o.matrix_world)
        tmp = bpy.data.meshes.new("t"); t.to_mesh(tmp); t.free()
        bm.from_mesh(tmp); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index = mapa[f.material_index] if f.material_index < len(mapa) else 0
        bpy.data.meshes.remove(tmp)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def pone(me, pos, rot=0.0, esc=1.0, padre=None):
    o = bpy.data.objects.new(me.name, me)
    o.location, o.rotation_euler, o.scale = pos, (0, 0, rot), (esc,) * 3
    bpy.context.scene.collection.objects.link(o)
    if padre:
        o.parent = padre
    return o


V = [ventana(2.5, 1.05, True, 1), ventana(2.3, 1.05, True, 0), ventana(2.4, 1.1, True, 2)]


def buhardilla():
    g = [caja((0.9, 0.9, 1.15), (0, 0.35, 0.58), CANT, 0.02, seg=1), caja((0.55, 0.05, 0.85), (0, -0.12, 0.55), VIDRIO, 0),
         extruye([(-0.55, 0)] + [(-0.55 * math.cos(math.pi * i / 10), 0.36 * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(0.55, 0)], 1.0, CANT, (0, 0.33, 1.15), bisel=0.015)]
    return une(g, "buhardilla")


BUH = buhardilla()


def acceso(ancho=1.7, alto=3.3):
    """arco de comercio en planta baja"""
    ar = arco(ancho, alto, 14)
    ex = [(-ancho / 2 - 0.22, 0)] + [(-(ancho / 2 + 0.22) * math.cos(math.pi * i / 14), alto - ancho / 2 + (ancho / 2 + 0.22) * math.sin(math.pi * i / 14)) for i in range(15)] + [(ancho / 2 + 0.22, 0)]
    g = [extruye(ex + ar[::-1], 0.20, CANT, (0, -0.06, 0), bisel=0.0), caja((ancho, 0.05, alto), (0, 0.16, alto / 2), VIDRIO, 0)]
    for x in (-ancho / 2 + 0.05, 0, ancho / 2 - 0.05):
        g.append(caja((0.08, 0.07, alto * 0.92), (x, 0.10, alto * 0.46), MAD, 0))
    g.append(caja((ancho, 0.07, 0.10), (0, 0.10, alto * 0.72), MAD, 0))
    g.append(caja((ancho, 0.09, 0.62), (0, 0.10, 0.31), MAD, 0.01, seg=1))
    return une(g, "acceso")


ACC = acceso()


def edificio(x, y0, largo, lado, mat, pisos, mansarda, toldo=None):
    """fachada continua a lo largo de Y; lado = -1 izquierda, 1 derecha; la fachada mira a la calle"""
    rot = math.pi / 2 if lado < 0 else -math.pi / 2  # la pieza mira a -Y y gira hacia la calle
    n = max(2, round(largo / 2.6))
    paso = largo / n
    prof = 8.0
    ph = [4.3] + [3.9, 3.6, 3.4][:pisos - 1]
    H = sum(ph)
    cx = x + lado * prof / 2
    yc = y0 + largo / 2
    caja((prof, largo, H), (cx, yc, H / 2), mat, 0)
    s = -lado
    # rodapié, almohadillado y molduras
    caja((0.26, largo, 0.75), (x + s * 0.10, yc, 0.375), CANT, 0.03, seg=1)
    for k in range(1, 6):
        caja((0.10, largo, 0.045), (x + s * 0.03, yc, 0.75 + k * 0.58), CANT, 0)
    z = 0
    for i, h in enumerate(ph):
        z += h
        caja((0.55 if i < len(ph) - 1 else 1.05, largo, 0.20 if i < len(ph) - 1 else 0.34), (x + s * 0.12, yc, z - 0.05), CANT, 0.05)
    for k in range(int(largo / 0.42)):
        caja((0.34, 0.15, 0.24), (x + s * 0.22, y0 + 0.21 + k * 0.42, H - 0.36), CANT, 0.0)
    # pilastras
    for i in range(n + 1):
        caja((0.22, 0.42, H - 4.6), (x + s * 0.06, y0 + min(max(paso * i, 0.2), largo - 0.2), 4.3 + (H - 4.6) / 2), CANT, 0.02, seg=1)
    # vanos
    for i in range(n):
        y = y0 + paso * (i + 0.5)
        pone(ACC, (x + s * 0.02, y, 0.0), rot)
        if toldo is not None and i % 2 == 0:
            t = extruye([(0, 0), (1.25, -0.55), (1.25, -0.72), (0, -0.05)], 2.1, toldo, (x + s * 0.12, y, 3.35), (0, 0, 0 if s > 0 else math.pi))
        z = 4.3
        for j in range(1, len(ph)):
            pone(V[(j - 1) % 3], (x + s * 0.03, y, z + 0.25), rot)
            z += ph[j]
    if mansarda:
        bm = bmesh.new()
        a, b, h = 0.25, 1.9, 2.7
        xs = [x + lado * a, x + lado * b, x + lado * (prof - 1), x + lado * (prof - 0.2)]
        for yy, dy in ((y0 + 0.15, 1.2), (y0 + largo - 0.15, -1.2)):
            [bm.verts.new(p) for p in ((xs[0], yy, H), (xs[1], yy + dy, H + h), (xs[2], yy + dy, H + h), (xs[3], yy, H))]
        bm.verts.ensure_lookup_table(); q = bm.verts
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 3, 2, 1), (4, 5, 6, 7)):
            bm.faces.new([q[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        _obj("mansarda", bm, PIZ.m)
        caja((0.3, largo - 2.4, 0.18), (x + lado * b, yc, H + h), CANT, 0.03)
        for i in range(n):
            pone(BUH, (x + lado * 0.55, y0 + paso * (i + 0.5), H + 0.25), rot)
    else:
        caja((0.35, largo, 0.7), (x + lado * 0.2, yc, H + 0.4), CANT, 0.03)
        for i in range(n + 1):
            torno([(0.0, 0.95), (0.10, 0.85), (0.16, 0.62), (0.08, 0.42), (0.12, 0.30), (0.19, 0.20), (0.19, 0)], CANT, (x + lado * 0.2, y0 + min(max(paso * i, 0.3), largo - 0.3), H + 0.75), 12)
    return H


X = 7.4
y = -7.0
for k, (lg, p, m) in enumerate(((13, 3, True), (10.5, 3, False), (13, 4, True), (10.5, 3, False), (13, 3, True), (13, 4, False))):
    edificio(-X, y, lg - 0.05, -1, PIEDRA[k % 4], p, m, TELA[k % 3])
    y += lg
y = -9.0
for k, (lg, p, m) in enumerate(((10.5, 3, False), (13, 4, True), (10.5, 3, False), (13, 3, True), (13, 4, False), (13, 3, True))):
    edificio(X, y, lg - 0.05, 1, PIEDRA[(k + 2) % 4], p, m, TELA[(k + 1) % 3])
    y += lg

# remate de la calle: torre de reloj con cúpula
yt = 66
caja((9, 8, 13), (0, yt + 4, 6.5), PIEDRA[2], 0.05)
caja((10, 9, 0.5), (0, yt + 4, 13), CANT, 0.08)
caja((4.2, 4.2, 8), (0, yt + 2.4, 17), PIEDRA[0], 0.05)
caja((4.9, 4.9, 0.45), (0, yt + 2.4, 21), CANT, 0.08)
torno([(2.0, 0), (2.0, 0.7), (1.85, 1.5), (1.45, 2.4), (0.85, 3.05), (0.4, 3.3), (0.4, 4.0), (0.12, 4.3), (0.03, 5.6)], PIZ.m, (0, yt + 2.4, 21.2), 24)
cilindro(1.15, 0.12, (0, yt + 0.28, 18.4), liso("#EADFC4", 0.6), rot=(math.pi / 2, 0, 0))
for a in (0.9, 3.5):
    o = caja((0.09, 0.05, 0.85), (0.36 * math.sin(a), yt + 0.18, 18.4 + 0.36 * math.cos(a)), HIERRO, 0, (0, a, 0))
pone(ACC, (0, yt + 0.0, 0), 0, 1.9)

# ------------------------------------------------------------------ suelo
AD = Mat("adoquin")
v = AD.coord("Object")
br = AD.nodo("ShaderNodeTexBrick", offset=0.5, e={"Scale": 1.0, "Mortar Size": 0.018, "Mortar Smooth": 0.6, "Brick Width": 0.30, "Row Height": 0.17, "Color1": hexa("#7B6B56"), "Color2": hexa("#5E503F"), "Mortar": hexa("#33291F")})
ru = AD.ruido(0.35, 5, v)
mx = AD.nodo("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", e={"Factor": 0.7})
AD.une(v, br.inputs["Vector"]); AD.une(br.outputs["Color"], mx.inputs[6]); AD.une(ru.outputs["Fac"], mx.inputs[7]); AD.une(mx.outputs[2], AD.b.inputs["Base Color"])
AD.relieve(br.outputs["Fac"], -0.5, 0.02)
AD.pon(rug=0.42)
caja((9.6, 100, 0.1), (0, 40, -0.05), AD.m, 0)
for s in (-1, 1):
    caja((2.8, 100, 0.24), (s * 6.1, 40, 0.02), yeso("#A99A80", "#7B6C54", 1.4, 0.8, 0.2), 0.03)
RIEL = liso("#8B8276", 0.25, 1.0)
for x in (0.55, 1.98):
    caja((0.07, 100, 0.03), (x, 40, 0.004), RIEL, 0)

# faroles y alambrado
def farol():
    g = [torno([(0.20, 0), (0.20, 0.35), (0.11, 0.50), (0.075, 0.9), (0.05, 1.2), (0.045, 3.3), (0.075, 3.4), (0.04, 3.5), (0.04, 3.62)], HIERRO, n=12),
         torno([(0.10, 3.62), (0.17, 4.10), (0.19, 4.12), (0.05, 4.36), (0.02, 4.55)], liso("#D8C49A", 0.3, brillo=0.25), n=6), torno([(0.20, 4.10), (0.20, 4.15), (0.06, 4.38), (0.02, 4.58)], HIERRO, n=6),
         caja((0.75, 0.035, 0.035), (0, 0, 3.32), HIERRO, 0)]
    return une(g, "farol")


F = farol()
for k in range(8):
    for s in (-1, 1):
        pone(F, (s * 4.95, 1.5 + k * 8.4 + (0 if s < 0 else 4.2), 0.12), 0)
for k in range(7):
    yy = 5 + 9.5 * k
    for s in (-1, 1):
        cilindro(0.075, 7.2, (s * 4.75, yy, 3.7), HIERRO, r2=0.05, n=10)
    tubo([(-4.75 + 9.5 * i / 10, yy, 7.0 - 0.35 * (1 - ((i - 5) / 5) ** 2)) for i in range(11)], 0.012, HIERRO, res=1)
tubo([(1.27, -8, 6.6), (1.27, 75, 6.6)], 0.014, HIERRO, res=1)


# ------------------------------------------------------------------ tranvía eléctrico
def tranvia():
    e = vacio()
    AM, CR, RO = liso("#C89A3A", 0.35, capa=0.5), liso("#E4D3A8", 0.4, capa=0.4), liso("#6E1A17", 0.35, capa=0.5)
    L, W = 7.4, 2.15
    caja((W, L, 0.95), (0, 0, 1.15), RO, 0.05, padre=e)
    caja((W + 0.02, L - 0.4, 0.10), (0, 0, 1.62), AM, 0.02, padre=e)
    caja((W - 0.10, L - 1.9, 1.25), (0, 0, 2.22), VIDRIO, 0.02, padre=e)
    for s in (-1, 1):
        for i in range(8):
            caja((0.10, 0.12, 1.3), (s * (W / 2 - 0.04), -(L - 1.9) / 2 + (L - 1.9) * i / 7, 2.22), CR, 0.01, padre=e, seg=1)
        for yy in (-L / 2 + 0.08, L / 2 - 0.08):
            caja((0.09, 0.09, 1.5), (s * (W / 2 - 0.09), yy, 2.2), CR, 0.01, padre=e, seg=1)
    caja((W + 0.12, L + 0.35, 0.13), (0, 0, 2.95), CR, 0.05, padre=e)
    caja((W - 0.75, L - 1.2, 0.30), (0, 0, 3.14), CR, 0.05, padre=e)
    caja((W - 0.55, L - 0.9, 0.07), (0, 0, 3.32), liso("#5B4A38", 0.7), 0.03, padre=e)
    caja((1.5, L - 1.6, 0.30), (0, 0, 0.55), HIERRO, 0.02, padre=e)
    for s in (-1, 1):
        for yy in (-1.5, -0.7, 0.7, 1.5):
            cilindro(0.36, 0.09, (s * 0.72, yy * 1.35, 0.38), HIERRO, rot=(0, math.pi / 2, 0), padre=e, n=20)
    torno([(0, 0.10), (0.13, 0.09), (0.17, 0), (0.12, -0.1), (0, -0.12)], liso("#FFE3A6", 0.2, brillo=6.0), (0, -L / 2 - 0.05, 1.45), 20, (math.pi / 2, 0, 0), e)
    caja((1.25, 0.05, 0.30), (0, -L / 2 - 0.02, 2.72), HIERRO, 0.01, padre=e)
    texto("ZÓCALO", 0.24, liso("#F0DFAE", 0.6, brillo=0.6), (0, -L / 2 - 0.06, 2.65), (math.pi / 2, 0, 0), e, prof=0.004)
    texto("204", 0.40, liso("#E9CF86", 0.5), (0, -L / 2 - 0.012, 0.92), (math.pi / 2, 0, 0), e, prof=0.004)
    tubo([(0, 0.5, 3.35), (0, 3.2, 6.55)], 0.022, HIERRO, padre=e)
    # conductor
    caja((0.42, 0.26, 0.75), (0, -L / 2 + 0.42, 1.95), liso("#1D1B22", 0.9), 0.08, padre=e)
    esfera(0.115, (0, -L / 2 + 0.42, 2.48), liso("#8C6246", 0.7), e, 2)
    cilindro(0.13, 0.09, (0, -L / 2 + 0.42, 2.60), liso("#1D1B22", 0.8), padre=e, n=20)
    return e


TR = tranvia()


# ------------------------------------------------------------------ peatones (siluetas de época) y coches de caballos
def persona(tipo, col):
    PIEL = liso("#7E573C", 0.8)
    t = liso(col, 0.92)
    if tipo == "dama":
        g = [torno([(0, 1.44), (0.10, 1.42), (0.17, 1.34), (0.15, 1.18), (0.10, 1.04), (0.15, 0.92), (0.24, 0.6), (0.34, 0.2), (0.40, 0.02), (0, 0.02)], t, n=16),
             torno([(0, 0.07), (0.13, 0.055), (0.25, 0.01), (0.25, -0.005), (0, -0.005)], liso("#E3D3AE", 0.8), (0, 0, 1.70), 18), esfera(0.095, (0, 0, 1.58), PIEL, sub=2)]
        g += [torno([(0, 0.26), (0.032, 0.24), (0.046, -0.02), (0.036, -0.28), (0, -0.30)], t, (s * 0.20, -0.02, 1.13), 10, (0, s * -0.12, 0)) for s in (-1, 1)]
    elif tipo == "campesino":
        g = [torno([(0, 1.42), (0.10, 1.41), (0.21, 1.33), (0.20, 1.1), (0.18, 0.86), (0, 0.84)], t, n=14),
             torno([(0, 0.17), (0.09, 0.15), (0.115, 0.03), (0.30, 0.055), (0.31, 0.045), (0.10, 0.0), (0, 0.0)], liso("#CDB178", 0.9), (0, 0, 1.63), 20), esfera(0.095, (0, 0, 1.56), PIEL, sub=2)]
        g += [torno([(0, 0.44), (0.09, 0.42), (0.085, 0.05), (0.07, -0.42), (0, -0.43)], liso("#D9CBA9", 0.95), (s * 0.095, s * 0.10, 0.44), 10, (s * 0.20, 0, 0)) for s in (-1, 1)]
        g += [torno([(0, 0.28), (0.045, 0.26), (0.05, 0), (0.035, -0.28), (0, -0.3)], t, (s * 0.25, 0, 1.08), 10, (0, s * -0.1, 0)) for s in (-1, 1)]
    else:
        g = [torno([(0, 1.45), (0.09, 1.44), (0.21, 1.36), (0.20, 1.12), (0.18, 0.88), (0.22, 0.62), (0, 0.62)], t, n=14),
             cilindro(0.105, 0.15, (0, 0, 1.76), liso("#120F0E", 0.5), n=20), cilindro(0.17, 0.018, (0, 0, 1.69), liso("#120F0E", 0.5), n=20), esfera(0.095, (0, 0, 1.60), PIEL, sub=2)]
        g += [torno([(0, 0.44), (0.085, 0.42), (0.075, 0.05), (0.06, -0.42), (0, -0.43)], liso("#26211E", 0.9), (s * 0.09, s * 0.13, 0.44), 10, (s * 0.27, 0, 0)) for s in (-1, 1)]
        g += [torno([(0, 0.28), (0.05, 0.26), (0.05, 0), (0.035, -0.28), (0, -0.3)], t, (s * 0.24, -s * 0.05, 1.08), 10, (-s * 0.2, s * -0.1, 0)) for s in (-1, 1)]
    return une(g, tipo)


bpy.context.view_layer.update()
GENTE = [persona("dama", "#C9B58D"), persona("dama", "#6A2F2A"), persona("senor", "#2B2523"), persona("senor", "#5A4C3C"), persona("campesino", "#E2D7B8")]
CAMINAN = []
for i in range(40):
    s = rng.choice((-1, 1))
    yy = rng.uniform(11.0, 50)
    xx = s * rng.uniform(5.2, 6.7) if rng.random() < 0.78 else rng.uniform(-3.6, -0.6)
    d = rng.choice((-1, 1))
    o = pone(rng.choice(GENTE), (xx, yy, 0.14 if abs(xx) > 4.8 else 0), 0 if d < 0 else math.pi, rng.uniform(0.92, 1.05))
    CAMINAN.append((o, xx, yy, d * rng.uniform(0.7, 1.2), rng.uniform(0, 6)))


def coche(pos, d):
    """coche de punto tirado por un caballo"""
    e = vacio(pos, (0, 0, 0 if d < 0 else math.pi))
    N = liso("#171210", 0.3, capa=0.6)
    caja((1.15, 1.35, 0.55), (0, 0.9, 1.05), N, 0.10, padre=e, seg=3)
    extruye([(0, 0), (1.15, 0), (1.2, 0.5), (0.95, 0.95), (0.3, 1.1), (0.05, 0.75)], 1.2, liso("#241C18", 0.7), (0, 0.55, 1.3), (0, 0, math.pi / 2), e, 0.05)
    for s in (-1, 1):
        for yy, r in ((1.35, 0.55), (-0.25, 0.42)):
            tubo([(s * 0.68, yy + r * math.cos(a), r + r * math.sin(a)) for a in (2 * math.pi * i / 28 for i in range(28))], 0.028, N, padre=e, cerrado=True, res=1)
            for i in range(5):
                a = math.pi * i / 5
                tubo([(s * 0.68, yy - r * math.cos(a), r - r * math.sin(a)), (s * 0.68, yy + r * math.cos(a), r + r * math.sin(a))], 0.013, N, padre=e, res=1)
        tubo([(s * 0.36, 0.0, 0.85), (s * 0.36, -2.6, 1.0)], 0.022, N, padre=e, res=1)
    caja((0.9, 0.45, 0.08), (0, -0.15, 1.30), N, 0.03, padre=e)
    caja((0.40, 0.26, 0.62), (0, -0.10, 1.66), liso("#2A2420", 0.9), 0.09, padre=e)
    esfera(0.105, (0, -0.10, 2.10), liso("#7E573C", 0.8), e, 2)
    cilindro(0.11, 0.17, (0, -0.10, 2.26), liso("#120F0E", 0.5), padre=e, n=16)
    C = liso("#3A2418", 0.55)
    cu = esfera(1.0, (0, -1.75, 1.18), C, e, 3); cu.scale = (0.27, 0.78, 0.32)
    tubo([(0, -2.32, 1.30), (0, -2.60, 1.65), (0, -2.75, 1.86)], 0.15, C, padre=e)
    ca = esfera(1.0, (0, -2.95, 1.84), C, e, 2); ca.scale = (0.095, 0.27, 0.115); ca.rotation_euler = (0.55, 0, 0)
    pat = []
    for s in (-1, 1):
        for yy, f in ((-2.25, 0), (-1.2, math.pi)):
            p = vacio((s * 0.15, yy, 1.0), padre=e)
            torno([(0, 0.05), (0.10, 0), (0.065, -0.45), (0.045, -0.85), (0.06, -0.98), (0, -1.0)], C, n=8, padre=p)
            pat.append((p, f + (0 if s < 0 else math.pi)))
    return e, pat, pos, d


COCHES = [coche((-2.3, 19.5, 0), -1), coche((-2.9, 30.0, 0), 1), coche((3.4, 24.0, 0), -1)]

# ------------------------------------------------------------------ luz de tarde y cámara
sol = bpy.data.lights.new("sol", "SUN")
sol.energy, sol.color, sol.angle = 7.5, hexa("#FFD49A")[:3], 0.012
os_ = bpy.data.objects.new("sol", sol)
os_.rotation_euler = (math.radians(40), 0, math.radians(-150))
bpy.context.scene.collection.objects.link(os_)
# cielo: plano con degradado, visible solo para la cámara
CI = Mat("cielo")
co = CI.coord("Generated")
sp = CI.nodo("ShaderNodeSeparateXYZ"); CI.une(co, sp.inputs[0])
rp = CI.rampa(sp.outputs["Z"], [(0.0, "#F2D7A4"), (0.45, "#D9B98A"), (1.0, "#9C8A74")])
nb = CI.ruido(3.2, 8, co, 0.6, 0.6)
mz = CI.nodo("ShaderNodeMix", data_type="RGBA", e={7: hexa("#F6E6C4")})
rf = CI.rampa(nb.outputs["Fac"], [(0.50, "#000000"), (0.74, "#8A8A8A")])
CI.une(rf.outputs["Color"], mz.inputs[0]); CI.une(rp.outputs["Color"], mz.inputs[6])
CI.une(mz.outputs[2], CI.b.inputs["Emission Color"]); CI.b.inputs["Emission Strength"].default_value = 0.85
CI.b.inputs["Base Color"].default_value = (0, 0, 0, 1)
ci = caja((260, 0.1, 190), (0, 120, 88), CI.m, 0)
for a in ("visible_diffuse", "visible_glossy", "visible_shadow"):
    setattr(ci, a, False)
cam = Camara(26)


def anima(t):
    u = clamp(t / DUR)
    TR.location = (1.27, mezcla(19.0, 9.2, 0.85 * u + 0.15 * suave(u)), 0)
    for o, xx, yy, v, f in CAMINAN:
        o.location = (xx, yy + v * t, o.location.z)
        o.location.z = (0.14 if abs(xx) > 4.8 else 0) + 0.018 * abs(math.sin(5.4 * t + f))
        o.rotation_euler.y = 0.02 * math.sin(5.4 * t + f)
    for e, pat, pos, d in COCHES:
        e.location = (pos[0], pos[1] + d * 1.7 * t, 0)
        for p, f in pat:
            p.rotation_euler = (0.42 * math.sin(6.2 * t + f), 0, 0)
    w = 0.6 * u + 0.4 * suave(u)
    pos = mezcla((-1.7, -5.6, 3.9), (-0.9, -0.6, 2.2), w)
    mira = mezcla((0.4, 22, 5.6), (0.5, 22, 4.9), w)
    cam.pon(pos + respiro(t) * 3, mira, foco=(1.2, mezcla(16, 8, w), 2), f=5.6, lente=mezcla(25, 28, w))


corre("e3", DUR, anima, muestras=20, exposicion=0.55)
