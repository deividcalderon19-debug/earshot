"""Utilidades compartidas por las tomas de Blender: materiales procedurales, geometría y ciclo de render.

Cada toma (e1_biblioteca.py, e3_calle.py, e4_escritorio.py) construye su escena una vez y luego llama a
`corre(...)`, que recorre los cuadros, coloca la animación con código y guarda un PNG por cuadro. Si el
proceso se interrumpe, al relanzarlo continúa con los cuadros que falten.
"""
import argparse
import math
import random
import sys
import time
from pathlib import Path

import bpy  # debe cargarse antes que bmesh
import bmesh
from mathutils import Matrix, Vector

RAIZ = Path(__file__).resolve().parent.parent
IMG = RAIZ / "public" / "img"
FUENTES = RAIZ / "blender" / "fuentes"
FPS = 30

# paleta del reel, en sRGB
SEPIA, BEIGE, OCRE, ROJO, NEGRO = "#6B4A2B", "#E6D6B4", "#C8963A", "#6E1A17", "#120D0A"


def hexa(h, a=1.0):
    """sRGB hexadecimal a lineal"""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


# ------------------------------------------------------------------ curvas de tiempo
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def suave(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def sale(x, p=3):
    return 1 - (1 - clamp(x)) ** p


def tramo(t, a, b, f=suave):
    return f((t - a) / (b - a))


def mezcla(a, b, u):
    if isinstance(a, (tuple, list, Vector)):
        return Vector([p + (q - p) * u for p, q in zip(a, b)])
    return a + (b - a) * u


# ------------------------------------------------------------------ nodos
class Mat:
    """ayudante para escribir materiales por nodos"""

    def __init__(self, nombre):
        self.m = bpy.data.materials.new(nombre)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.n = self.t.nodes
        self.b = next(x for x in self.n if x.type == "BSDF_PRINCIPLED")
        self.sal = next(x for x in self.n if x.type == "OUTPUT_MATERIAL")

    def nodo(self, tipo, **k):
        x = self.n.new(tipo)
        ent = k.pop("e", {})
        for a, v in k.items():
            setattr(x, a, v)
        for a, v in ent.items():
            x.inputs[a].default_value = v
        return x

    def une(self, a, b):
        self.t.links.new(a, b)

    def pon(self, **k):
        nombres = {"color": "Base Color", "rug": "Roughness", "metal": "Metallic", "brillo": "Emission Strength", "luz": "Emission Color",
                   "capa": "Coat Weight", "alfa": "Alpha", "sss": "Subsurface Weight", "espec": "Specular IOR Level", "trans": "Transmission Weight"}
        for a, v in k.items():
            self.b.inputs[nombres[a]].default_value = v
        return self

    def rampa(self, fuente, paradas):
        r = self.nodo("ShaderNodeValToRGB")
        el = r.color_ramp.elements
        while len(el) < len(paradas):
            el.new(0.5)
        for e, (p, c) in zip(el, paradas):
            e.position = p
            e.color = c if isinstance(c, tuple) else hexa(c)
        self.une(fuente, r.inputs["Fac"])
        return r

    def ruido(self, escala, detalle=6, vector=None, dist=0.0, rug=0.55):
        r = self.nodo("ShaderNodeTexNoise", e={"Scale": escala, "Detail": detalle, "Distortion": dist, "Roughness": rug})
        if vector is not None:
            self.une(vector, r.inputs["Vector"])
        return r

    def coord(self, cual="Object", escala=(1, 1, 1)):
        c = self.nodo("ShaderNodeTexCoord")
        m = self.nodo("ShaderNodeMapping")
        m.inputs["Scale"].default_value = escala
        self.une(c.outputs[cual], m.inputs["Vector"])
        return m.outputs["Vector"]

    def relieve(self, fuente, fuerza=0.3, dist=0.002):
        r = self.nodo("ShaderNodeBump", e={"Strength": fuerza, "Distance": dist})
        self.une(fuente, r.inputs["Height"])
        self.une(r.outputs["Normal"], self.b.inputs["Normal"])
        return r


_cache = {}


def cacheado(f):
    def g(*a, **k):
        llave = (f.__name__, a, tuple(sorted(k.items())))
        if llave not in _cache:
            _cache[llave] = f(*a, **k)
        return _cache[llave]
    return g


@cacheado
def madera(claro="#6A3E1E", oscuro="#2A140A", eje="X", rug=0.42, escala=1.0):
    m = Mat("madera")
    e = {"X": (1.2, 14, 14), "Y": (14, 1.2, 14), "Z": (14, 14, 1.2)}[eje]
    v = m.coord("Object", tuple(x * escala for x in e))
    a = m.ruido(1.6, 8, v, 1.2)
    b = m.ruido(9, 4, v, 0.2)
    c = m.rampa(a.outputs["Fac"], [(0.30, oscuro), (0.52, claro), (0.70, oscuro)])
    mx = m.nodo("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", e={"Factor": 0.45})
    m.une(c.outputs["Color"], mx.inputs[6])
    m.une(b.outputs["Fac"], mx.inputs[7])
    m.une(mx.outputs[2], m.b.inputs["Base Color"])
    m.relieve(b.outputs["Fac"], 0.18, 0.0015)
    return m.pon(rug=rug, capa=0.12).m


@cacheado
def lomo():
    """encuadernaciones: un color por libro (isla de malla) y filetes dorados según la altura en UV"""
    m = Mat("lomo")
    g = m.nodo("ShaderNodeNewGeometry")
    c = m.rampa(g.outputs["Random Per Island"], [
        (0.00, "#2B120B"), (0.16, "#4A1D10"), (0.30, "#5E1613"), (0.42, "#6B4323"), (0.55, "#8A6A3E"),
        (0.66, "#1F2A20"), (0.76, "#3A2416"), (0.86, "#B79A6A"), (0.94, "#20160F")])
    c.color_ramp.interpolation = "CONSTANT"
    v = m.coord("Object", (40, 40, 40))
    r = m.ruido(2.2, 6, v)
    mx = m.nodo("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY", e={"Factor": 0.55})
    m.une(c.outputs["Color"], mx.inputs[6])
    m.une(r.outputs["Fac"], mx.inputs[7])
    uv = m.nodo("ShaderNodeTexCoord")
    sep = m.nodo("ShaderNodeSeparateXYZ")
    m.une(uv.outputs["UV"], sep.inputs[0])
    suma = None
    for y, w in ((0.10, 0.006), (0.13, 0.003), (0.70, 0.004), (0.86, 0.004), (0.90, 0.006)):
        k = m.nodo("ShaderNodeMath", operation="COMPARE", e={1: y, 2: w})
        m.une(sep.outputs["Y"], k.inputs[0])
        if suma is None:
            suma = k.outputs[0]
        else:
            s = m.nodo("ShaderNodeMath", operation="MAXIMUM")
            m.une(suma, s.inputs[0]); m.une(k.outputs[0], s.inputs[1])
            suma = s.outputs[0]
    oro = m.nodo("ShaderNodeMix", data_type="RGBA")
    m.une(suma, oro.inputs["Factor"])
    m.une(mx.outputs[2], oro.inputs[6])
    oro.inputs[7].default_value = hexa("#C99A45")
    m.une(oro.outputs[2], m.b.inputs["Base Color"])
    m.une(suma, m.b.inputs["Metallic"])
    m.relieve(r.outputs["Fac"], 0.25, 0.001)
    return m.pon(rug=0.5).m


@cacheado
def cuero(color="#5A1A14", rug=0.46):
    m = Mat("cuero")
    v = m.coord("Object", (1, 1, 1))
    f = m.ruido(260, 3, v)
    g = m.ruido(9, 6, v)
    base = hexa(color)
    osc = tuple(x * 0.42 for x in base[:3]) + (1,)
    c = m.rampa(g.outputs["Fac"], [(0.3, osc), (0.68, base)])
    m.une(c.outputs["Color"], m.b.inputs["Base Color"])
    m.relieve(f.outputs["Fac"], 0.35, 0.0006)
    return m.pon(rug=rug, capa=0.15).m


@cacheado
def papel(claro="#EADCBC", oscuro="#C7AE7E", escala=1.0):
    m = Mat("papel")
    v = m.coord("Object", (1, 1, 1))
    g = m.ruido(7 * escala, 8, v, 0.6)
    f = m.ruido(180 * escala, 2, v)
    c = m.rampa(g.outputs["Fac"], [(0.32, oscuro), (0.62, claro)])
    m.une(c.outputs["Color"], m.b.inputs["Base Color"])
    m.relieve(f.outputs["Fac"], 0.12, 0.0004)
    return m.pon(rug=0.86, espec=0.2).m


@cacheado
def canto():
    """canto de un bloque de hojas: líneas finas"""
    m = Mat("canto")
    v = m.coord("Object", (3, 3, 900))
    f = m.ruido(1.0, 2, v)
    c = m.rampa(f.outputs["Fac"], [(0.35, "#A98C58"), (0.62, "#E2D0A6")])
    m.une(c.outputs["Color"], m.b.inputs["Base Color"])
    return m.pon(rug=0.9, espec=0.1).m


@cacheado
def laton(color="#C0903E", rug=0.28):
    m = Mat("laton")
    f = m.ruido(30, 5, m.coord())
    r = m.rampa(f.outputs["Fac"], [(0.3, (rug * 0.7,) * 3 + (1,)), (0.7, (rug * 1.7,) * 3 + (1,))])
    m.une(r.outputs["Color"], m.b.inputs["Roughness"])
    return m.pon(color=hexa(color), metal=1.0).m


@cacheado
def liso(color, rug=0.5, metal=0.0, brillo=0.0, capa=0.0):
    m = Mat("liso").pon(color=hexa(color), rug=rug, metal=metal, capa=capa)
    if brillo:
        m.pon(luz=hexa(color), brillo=brillo)
    return m.m


@cacheado
def yeso(claro="#B9A583", oscuro="#7A6748", escala=1.0, rug=0.9, fuerza=0.35):
    m = Mat("yeso")
    v = m.coord("Object")
    a = m.ruido(1.3 * escala, 9, v, 0.5, 0.65)
    b = m.ruido(38 * escala, 5, v)
    c = m.rampa(a.outputs["Fac"], [(0.28, oscuro), (0.66, claro)])
    m.une(c.outputs["Color"], m.b.inputs["Base Color"])
    m.relieve(b.outputs["Fac"], fuerza, 0.006)
    return m.pon(rug=rug, espec=0.25).m


@cacheado
def imagen(ruta, rug=0.42, brillo=0.0, sepia=0.0, capa=0.0):
    """textura de una imagen por UV; con brillo, se ilumina un poco a sí misma"""
    m = Mat(Path(ruta).stem)
    t = m.nodo("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(ruta), check_existing=True)
    t.extension = "EXTEND"
    sal = t.outputs["Color"]
    if sepia:
        bn = m.nodo("ShaderNodeRGBToBW")
        m.une(sal, bn.inputs[0])
        r = m.rampa(bn.outputs[0], [(0, "#120B07"), (0.5, "#8A6A45"), (1, "#EBDCBB")])
        x = m.nodo("ShaderNodeMix", data_type="RGBA", e={"Factor": sepia})
        m.une(sal, x.inputs[6]); m.une(r.outputs["Color"], x.inputs[7])
        sal = x.outputs[2]
    m.une(sal, m.b.inputs["Base Color"])
    if brillo:
        m.une(sal, m.b.inputs["Emission Color"])
        m.pon(brillo=brillo)
    return m.pon(rug=rug, capa=capa).m


# ------------------------------------------------------------------ geometría
def _obj(nombre, bm, mat=None, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, suaviza=False):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    if suaviza:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(nombre, me)
    if mat is not None:
        for x in (mat if isinstance(mat, (list, tuple)) else [mat]):
            me.materials.append(x)
    o.location, o.rotation_euler = pos, rot
    o.parent = padre
    bpy.context.scene.collection.objects.link(o)
    return o


def caja(d, pos=(0, 0, 0), mat=None, bisel=0.004, rot=(0, 0, 0), padre=None, seg=2, nombre="caja"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=d, verts=bm.verts)
    if bisel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bisel, min(d) * 0.45), segments=seg, affect="EDGES", profile=0.6)
    return _obj(nombre, bm, mat, pos, rot, padre)


def cilindro(r, h, pos=(0, 0, 0), mat=None, r2=None, n=32, rot=(0, 0, 0), padre=None, bisel=0.0, tapa=True, nombre="cilindro"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=tapa, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bisel:
        bordes = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.calc_face_angle(0)) > 1.0]
        bmesh.ops.bevel(bm, geom=bordes, offset=bisel, segments=2, affect="EDGES")
    for f in bm.faces:
        f.smooth = len(f.verts) == 4
    return _obj(nombre, bm, mat, pos, rot, padre)


def torno(perfil, mat=None, pos=(0, 0, 0), n=40, rot=(0, 0, 0), padre=None, nombre="torno"):
    """superficie de revolución a partir de [(radio, z), ...]"""
    bm = bmesh.new()
    anillos = []
    for r, z in perfil:
        anillos.append([bm.verts.new((max(r, 1e-5) * math.cos(a), max(r, 1e-5) * math.sin(a), z)) for a in (2 * math.pi * i / n for i in range(n))])
    for a, b in zip(anillos, anillos[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(nombre, bm, mat, pos, rot, padre, True)


def esfera(r, pos=(0, 0, 0), mat=None, padre=None, sub=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    return _obj("esfera", bm, mat, pos, padre=padre, suaviza=True)


def tubo(puntos, r, mat=None, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, cerrado=False, res=6):
    cu = bpy.data.curves.new("tubo", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = res // 2
    s = cu.splines.new("POLY")
    s.points.add(len(puntos) - 1)
    for p, q in zip(s.points, puntos):
        p.co = (*q, 1)
    s.use_cyclic_u = cerrado
    s.use_smooth = True
    if mat:
        cu.materials.append(mat)
    o = bpy.data.objects.new("tubo", cu)
    o.location, o.rotation_euler, o.parent = pos, rot, padre
    bpy.context.scene.collection.objects.link(o)
    return o


def hoja(w, h, mat, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, curva=0.0, n=8, dorso=None, nombre="hoja", grosor=0.0):
    """rectángulo con UV, tendido en XY; `curva` levanta las esquinas"""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    v = [[bm.verts.new(((i / n - 0.5) * w, (j / n - 0.5) * h, curva * ((2 * i / n - 1) ** 2 * 0.6 + (2 * j / n - 1) ** 2 * 0.4 + 0.5 * (2 * i / n - 1) * (2 * j / n - 1)))) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((v[j][i], v[j][i + 1], v[j + 1][i + 1], v[j + 1][i]))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[uv].uv = (a / n, b / n)
    o = _obj(nombre, bm, mat, pos, rot, padre, True)
    if grosor:
        s = o.modifiers.new("g", "SOLIDIFY")
        s.thickness = grosor
        s.offset = -1
        if dorso:
            o.data.materials.append(dorso)
            s.material_offset = 1
            s.material_offset_rim = 1
    return o


def extruye(contorno, fondo, mat=None, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, bisel=0.0, nombre="extr"):
    """contorno 2D (x, z) extruido a lo largo de y"""
    bm = bmesh.new()
    a = [bm.verts.new((x, -fondo / 2, z)) for x, z in contorno]
    b = [bm.verts.new((x, fondo / 2, z)) for x, z in contorno]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    n = len(a)
    for i in range(n):
        bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bisel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bisel, segments=2, affect="EDGES")
    return _obj(nombre, bm, mat, pos, rot, padre)


def arco(ancho, alto, n=14, x0=0.0):
    """contorno de vano con medio punto: base en z=0, clave en z=alto"""
    r = ancho / 2
    return [(x0 - r, 0)] + [(x0 - r * math.cos(math.pi * i / n), alto - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(x0 + r, 0)]


def texto(s, tam, mat, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, fuente="CormorantGaramond-Bold.ttf", prof=0.002, alinea="CENTER", bisel=0.0):
    c = bpy.data.curves.new("texto", "FONT")
    c.body = s
    c.font = bpy.data.fonts.load(str(FUENTES / fuente), check_existing=True)
    c.size = tam
    c.extrude = prof
    c.bevel_depth = bisel
    c.align_x = alinea
    c.align_y = "CENTER"
    c.materials.append(mat)
    o = bpy.data.objects.new("texto", c)
    o.location, o.rotation_euler, o.parent = pos, rot, padre
    bpy.context.scene.collection.objects.link(o)
    return o


def vacio(pos=(0, 0, 0), rot=(0, 0, 0), padre=None):
    o = bpy.data.objects.new("vacio", None)
    o.location, o.rotation_euler, o.parent = pos, rot, padre
    bpy.context.scene.collection.objects.link(o)
    return o


def copia(o, pos=None, rot=None, esc=None, padre=None):
    c = bpy.data.objects.new(o.name, o.data)
    c.location = o.location if pos is None else pos
    c.rotation_euler = o.rotation_euler if rot is None else rot
    c.scale = o.scale if esc is None else esc
    c.parent = padre
    bpy.context.scene.collection.objects.link(c)
    return c


# ------------------------------------------------------------------ luz, cámara y render
def area(pos, mira, fuerza, tam=1.0, color="#FFD9A0", tam_y=None, camara=False):
    l = bpy.data.lights.new("area", "AREA")
    l.energy, l.color = fuerza, hexa(color)[:3]
    l.shape = "RECTANGLE"
    l.size, l.size_y = tam, tam_y or tam
    o = bpy.data.objects.new("area", l)
    o.location = pos
    o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = camara
    bpy.context.scene.collection.objects.link(o)
    return o


def punto(pos, fuerza, radio=0.05, color="#FFB765"):
    l = bpy.data.lights.new("punto", "POINT")
    l.energy, l.color, l.shadow_soft_size = fuerza, hexa(color)[:3], radio
    o = bpy.data.objects.new("punto", l)
    o.location = pos
    bpy.context.scene.collection.objects.link(o)
    return o


def haz(a, b, r1, r2, fuerza=0.12, color="#FFE2B0"):
    """rayo de luz fingido: cono sin volumen, con emisión que se desvanece en los bordes y a lo largo"""
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=r2, radius2=r1, depth=(b - a).length)
    m = Mat("haz")
    m.n.remove(m.b)
    em = m.nodo("ShaderNodeEmission", e={"Color": hexa(color)})
    tr = m.nodo("ShaderNodeBsdfTransparent")
    mx = m.nodo("ShaderNodeAddShader")
    lw = m.nodo("ShaderNodeLayerWeight", e={"Blend": 0.35})
    inv = m.nodo("ShaderNodeMath", operation="SUBTRACT", e={0: 1.0})
    m.une(lw.outputs["Facing"], inv.inputs[1])
    pw = m.nodo("ShaderNodeMath", operation="POWER", e={1: 2.2})
    m.une(inv.outputs[0], pw.inputs[0])
    co = m.nodo("ShaderNodeTexCoord")
    sp = m.nodo("ShaderNodeSeparateXYZ")
    m.une(co.outputs["Generated"], sp.inputs[0])
    k = m.nodo("ShaderNodeMath", operation="MULTIPLY")
    m.une(pw.outputs[0], k.inputs[0]); m.une(sp.outputs["Z"], k.inputs[1])
    k2 = m.nodo("ShaderNodeMath", operation="MULTIPLY", e={1: fuerza})
    m.une(k.outputs[0], k2.inputs[0]); m.une(k2.outputs[0], em.inputs["Strength"])
    m.une(em.outputs[0], mx.inputs[0]); m.une(tr.outputs[0], mx.inputs[1])
    m.une(mx.outputs[0], m.sal.inputs["Surface"])
    o = _obj("haz", bm, m.m, (a + b) / 2, suaviza=True)
    o.rotation_euler = (a - b).to_track_quat("Z", "Y").to_euler()
    for v in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
        setattr(o, v, False)
    return o


def polvo(n, caja_min, caja_max, r=0.0016, fuerza=2.4, semilla=4, color="#FFDFA8"):
    """motas en suspensión; devuelve una función que las mueve con el tiempo"""
    rng = random.Random(semilla)
    m = liso(color, brillo=fuerza)
    base = esfera(1.0, (0, 0, -50), m, sub=1)
    motas = []
    for _ in range(n):
        p = Vector([rng.uniform(a, b) for a, b in zip(caja_min, caja_max)])
        o = copia(base, p, esc=(r * rng.uniform(0.5, 1.5),) * 3)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        motas.append((o, p, rng.uniform(0, 6.28), rng.uniform(0.4, 1.2)))

    def mueve(t):
        for o, p, f, v in motas:
            o.location = p + Vector((0.03 * math.sin(0.5 * v * t + f), 0.02 * math.cos(0.4 * v * t + 2 * f), 0.018 * v * t % 0.4 - 0.1))
    return mueve


class Camara:
    def __init__(self, lente=35):
        c = bpy.data.cameras.new("cam")
        c.lens = lente
        c.sensor_width = 36
        c.sensor_fit = "AUTO"
        c.clip_start, c.clip_end = 0.01, 400
        c.dof.use_dof = True
        c.dof.aperture_blades = 7
        self.c = c
        self.o = bpy.data.objects.new("cam", c)
        bpy.context.scene.collection.objects.link(self.o)
        bpy.context.scene.camera = self.o

    def pon(self, pos, mira, foco=None, f=2.8, lente=None, giro=0.0):
        pos, mira = Vector(pos), Vector(mira)
        self.o.location = pos
        q = (mira - pos).to_track_quat("-Z", "Y")
        self.o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(giro, 3, "Z")).to_euler()
        eje = (mira - pos).normalized()
        self.c.dof.focus_distance = max(0.05, (Vector(foco) - pos).dot(eje) if foco is not None else (mira - pos).length)
        self.c.dof.aperture_fstop = f
        if lente:
            self.c.lens = lente


def respiro(t, amp=0.0025, semilla=0.0):
    """oscilación mínima de cámara en mano"""
    return Vector((math.sin(t * 1.1 + semilla) + 0.5 * math.sin(t * 2.3 + 1.7 + semilla), 0.6 * math.cos(t * 0.9 + semilla), math.cos(t * 1.3 + 0.8 + semilla) + 0.4 * math.sin(t * 2.9 + semilla))) * amp


def escena(mundo="#1A120B", fuerza=0.25):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    w = bpy.data.worlds.new("mundo")
    s.world = w
    w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    bg.inputs[0].default_value = hexa(mundo)
    bg.inputs[1].default_value = fuerza
    return s


def corre(nombre, dur, anima, muestras=28, exposicion=0.0, look="AgX - Medium High Contrast"):
    """recorre los cuadros de la toma; admite --cuadros a,b,c para pruebas y --escala para la resolución"""
    ap = argparse.ArgumentParser()
    ap.add_argument("--cuadros", default="")
    ap.add_argument("--escala", type=float, default=0.75)
    ap.add_argument("--muestras", type=int, default=muestras)
    ap.add_argument("--sal", default=str(RAIZ / "public" / "blender" / nombre))
    ap.add_argument("--paso", type=int, default=1, help="renderiza uno de cada N cuadros; los intermedios los genera tools/interpola.py")
    ap.add_argument("--desde", type=int, default=0)
    ap.add_argument("--hasta", type=int, default=0)
    ap.add_argument("--filtro", default="ACCURATE,HIGH")
    ap.add_argument("--rebotes", type=int, default=3)
    ap.add_argument("--guarda", action="store_true", help="guarda además el .blend de la escena")
    a = ap.parse_args(sys.argv[1:])
    s = bpy.context.scene
    r = s.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = 1080, 1920
    r.resolution_percentage = round(a.escala * 100)
    r.use_persistent_data = True
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 96
    c = s.cycles
    c.device = "CPU"
    c.samples = a.muestras
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.05
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_prefilter, c.denoising_quality = a.filtro.split(",")
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = a.rebotes, min(2, a.rebotes), min(3, a.rebotes), 3, 8
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = look
    except TypeError:
        pass
    s.view_settings.exposure = exposicion
    sal = Path(a.sal)
    sal.mkdir(parents=True, exist_ok=True)
    total = round(dur * FPS)
    lista = [int(x) for x in a.cuadros.split(",")] if a.cuadros else sorted({*range(a.desde, a.hasta or total, a.paso), (a.hasta or total) - 1})
    if a.guarda:
        anima(0.0)
        bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "blender" / f"{nombre}.blend"), compress=True)
    t0, hechos = time.time(), 0
    for f in lista:
        ruta = sal / f"{f:04d}.jpg"
        if ruta.exists() and not a.cuadros:
            continue
        anima(f / FPS)
        s.frame_set(f)
        c.seed = f
        tmp = sal / f"tmp_{f:04d}.jpg"
        r.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        tmp.rename(ruta)
        hechos += 1
        print(f"@@ {nombre} {f + 1}/{total} {(time.time() - t0) / hechos:.1f} s/cuadro", flush=True)
    print(f"@@ {nombre} LISTO {hechos} cuadros", flush=True)
