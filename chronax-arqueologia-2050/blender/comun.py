"""Base común de las reconstrucciones en Blender (Cycles).

Cada escena de `escenas.py` levanta su geometría con estas utilidades y declara tomas: un recorrido de cámara
y varias posiciones clave. De cada clave se guarda un EXR con color lineal y profundidad. `tools/camara.py`
reproyecta esas claves sobre la geometría para obtener los 30 cuadros por segundo del recorrido.
Unidades en metros; eje Y hacia el norte, Z hacia arriba.
"""
import json
import math
import os
import random
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

RAIZ = Path(__file__).resolve().parent.parent
CLAVES = Path(os.environ.get("CLAVES", RAIZ / "cache" / "claves"))
ESC = float(os.environ.get("ESC", "1.1"))
SPP = int(os.environ.get("SPP", "20"))
pi = math.pi


def hexa(h, a=1.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


# ---------------------------------------------------------------- materiales
class Mat:
    def __init__(self, nombre):
        self.m = bpy.data.materials.new(nombre)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.n = self.t.nodes
        self.b = next(x for x in self.n if x.type == "BSDF_PRINCIPLED")
        self.sal = next(x for x in self.n if x.type == "OUTPUT_MATERIAL")

    def nodo(self, tipo, e=None, **k):
        x = self.n.new(tipo)
        for a, v in k.items():
            setattr(x, a, v)
        for a, v in (e or {}).items():
            x.inputs[a].default_value = v
        return x

    def une(self, a, b):
        self.t.links.new(a, b)

    def pon(self, **k):
        nom = {"color": "Base Color", "rug": "Roughness", "metal": "Metallic", "brillo": "Emission Strength", "luz": "Emission Color",
               "capa": "Coat Weight", "alfa": "Alpha", "sss": "Subsurface Weight", "espec": "Specular IOR Level", "trans": "Transmission Weight"}
        for a, v in k.items():
            self.b.inputs[nom[a]].default_value = v
        return self

    def rampa(self, fuente, paradas):
        r = self.nodo("ShaderNodeValToRGB")
        el = r.color_ramp.elements
        while len(el) < len(paradas):
            el.new(0.5)
        for e, (p, c) in zip(el, paradas):
            e.position, e.color = p, (c if isinstance(c, tuple) else hexa(c))
        self.une(fuente, r.inputs["Fac"])
        return r.outputs["Color"]

    def ruido(self, escala, detalle=5, v=None, dist=0.0, rug=0.6):
        r = self.nodo("ShaderNodeTexNoise", {"Scale": escala, "Detail": detalle, "Distortion": dist, "Roughness": rug})
        self.une(v if v is not None else self.pos(), r.inputs["Vector"])
        return r.outputs["Fac"]

    def pos(self, esc=(1, 1, 1), cual="pos"):
        if cual == "pos":
            s = self.nodo("ShaderNodeNewGeometry").outputs["Position"]
        else:
            s = self.nodo("ShaderNodeTexCoord").outputs[cual]
        m = self.nodo("ShaderNodeMapping")
        m.inputs["Scale"].default_value = esc
        self.une(s, m.inputs["Vector"])
        return m.outputs["Vector"]

    def muro(self, esc=1.0):
        """coordenada para muros alineados: (x+y, z)"""
        s = self.nodo("ShaderNodeSeparateXYZ")
        self.une(self.pos(), s.inputs[0])
        a = self.nodo("ShaderNodeMath", operation="ADD")
        self.une(s.outputs[0], a.inputs[0]); self.une(s.outputs[1], a.inputs[1])
        c = self.nodo("ShaderNodeCombineXYZ")
        self.une(a.outputs[0], c.inputs[0]); self.une(s.outputs[2], c.inputs[1])
        m = self.nodo("ShaderNodeMapping"); m.inputs["Scale"].default_value = (esc, esc, esc)
        self.une(c.outputs[0], m.inputs["Vector"])
        return m.outputs["Vector"]

    def mezcla(self, a, b, f, modo="MIX"):
        x = self.nodo("ShaderNodeMix", data_type="RGBA", blend_type=modo)
        for ent, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, (int, float)):
                ent.default_value = v
            elif isinstance(v, str):
                ent.default_value = hexa(v)
            elif isinstance(v, tuple):
                ent.default_value = v
            else:
                self.une(v, ent)
        return x.outputs[2]

    def color(self, s):
        self.une(s, self.b.inputs["Base Color"]); return self

    def relieve(self, s, fuerza=0.4, dist=0.05):
        r = self.nodo("ShaderNodeBump", {"Strength": fuerza, "Distance": dist})
        self.une(s, r.inputs["Height"]); self.une(r.outputs["Normal"], self.b.inputs["Normal"])
        return self


_mats = {}


def guarda(f):
    def g(*a, **k):
        ll = (f.__name__, a, tuple(sorted(k.items())))
        if ll not in _mats:
            _mats[ll] = f(*a, **k)
        return _mats[ll]
    return g


@guarda
def estuco(c="#D9C7A3", c2=None, gasto=0.5, esc=1.0, rug=0.85):
    """aplanado de cal con manchas y escurrimientos"""
    m = Mat("estuco")
    a = m.ruido(0.35 * esc, 6); b = m.ruido(2.2 * esc, 5, m.pos((1, 1, 0.18)))
    k = m.mezcla(c, c2 or "#8E7A5C", m.rampa(a, [(0.42, (0, 0, 0, 1)), (0.75, (gasto,) * 3 + (1,))]))
    k = m.mezcla(k, "#5B4A36", m.rampa(b, [(0.52, (0, 0, 0, 1)), (0.8, (gasto * .7,) * 3 + (1,))]))
    return m.color(k).relieve(m.ruido(6 * esc, 6), 0.35, 0.06 / esc).pon(rug=rug).m


@guarda
def piedra(c="#8C7B66", c2="#6E6050", j="#4A4036", ancho=0.8, alto=0.4, junta=0.03, rug=0.9):
    """mampostería o sillería"""
    m = Mat("piedra")
    t = m.nodo("ShaderNodeTexBrick", {"Scale": 1.0, "Mortar Size": junta, "Brick Width": ancho, "Row Height": alto, "Color1": hexa(c), "Color2": hexa(c2), "Mortar": hexa(j), "Bias": 0.0, "Mortar Smooth": .4})
    m.une(m.muro(), t.inputs["Vector"])
    k = m.mezcla(t.outputs["Color"], "#3E352B", m.rampa(m.ruido(0.5, 7), [(0.45, (0, 0, 0, 1)), (0.8, (.55, .55, .55, 1))]))
    b = m.mezcla(m.ruido(5, 6), t.outputs["Fac"], 0.35)
    # en las caras horizontales la hilada no tiene sentido: piso de mortero gastado
    ge = m.nodo("ShaderNodeNewGeometry"); sz = m.nodo("ShaderNodeSeparateXYZ"); m.une(ge.outputs["Normal"], sz.inputs[0]); lla = m.rampa(sz.outputs[2], [(0.72, (0, 0, 0, 1)), (0.88, (1, 1, 1, 1))])
    pi_ = m.rampa(m.ruido(0.16, 8), [(0.3, c2), (0.5, c), (0.75, "#C2B596")]); k = m.mezcla(k, pi_, lla); b = m.mezcla(b, m.ruido(3, 7), lla)
    return m.color(k).relieve(b, 0.5, -0.05).pon(rug=rug).m


@guarda
def roca(c="#7A6A58", c2="#4B4036", esc=1.0):
    m = Mat("roca")
    a = m.ruido(0.6 * esc, 9, rug=.7)
    return m.color(m.rampa(a, [(0.3, c2), (0.55, c), (0.75, "#A0907A")])).relieve(m.ruido(2.2 * esc, 9, rug=.7), 0.9, 0.12 / esc).pon(rug=.95).m


@guarda
def suelo(c1="#8A7650", c2="#6B6A3A", c3="#A08C64", esc=1.0):
    """tierra y pasto mezclados por ruido en dos escalas"""
    m = Mat("suelo")
    a = m.ruido(0.03 * esc, 6); b = m.ruido(0.7 * esc, 7)
    k = m.rampa(a, [(0.36, c1), (0.5, c2), (0.66, c3)])
    k = m.mezcla(k, m.rampa(b, [(0.3, c2), (0.7, c3)]), 0.4)
    return m.color(k).relieve(b, 0.5, 0.15 / esc).pon(rug=1.0).m


@guarda
def liso(c, rug=0.8, metal=0.0, var=0.25, esc=1.0):
    m = Mat("liso")
    k = m.mezcla(c, "#000000", m.rampa(m.ruido(1.5 * esc, 5), [(0.4, (0, 0, 0, 1)), (0.9, (var,) * 3 + (1,))]))
    return m.color(k).relieve(m.ruido(9 * esc, 5), 0.15, 0.03 / esc).pon(rug=rug, metal=metal).m


@guarda
def paja(c="#9C865C", c2="#54452C", esc=1.0):
    m = Mat("paja")
    a = m.ruido(9 * esc, 6, m.pos((1, 1, 0.22)))
    k = m.mezcla(m.rampa(a, [(0.3, c2), (0.62, c)]), "#4A3A20", m.rampa(m.ruido(.8), [(.45, (0, 0, 0, 1)), (.8, (.5, .5, .5, 1))]))
    return m.color(k).relieve(a, 0.9, 0.12 / esc).pon(rug=1).m


@guarda
def madera(c="#6A4526", c2="#3A2413", esc=1.0, rug=.7):
    m = Mat("madera")
    a = m.ruido(3 * esc, 7, m.pos((1, 1, .15)), .6)
    return m.color(m.rampa(a, [(.3, c2), (.62, c)])).relieve(a, .4, .03 / esc).pon(rug=rug).m


@guarda
def agua(c="#1E4A4A", ola=0.25, esc=1.0, rug=.06):
    m = Mat("agua")
    m.color(m.mezcla(c, "#0C2A30", m.ruido(.02 * esc, 4)))
    return m.relieve(m.ruido(.9 * esc, 5, m.pos((1, 1.6, 1))), ola, .25 / esc).pon(rug=rug, espec=.8).m


@guarda
def hoja(c="#4E6B2C", c2="#2C4218"):
    m = Mat("hoja")
    i = m.nodo("ShaderNodeObjectInfo").outputs["Random"]
    k = m.mezcla(c, c2, i); k = m.mezcla(k, "#8A8A3C", m.rampa(m.ruido(.5, 3), [(.5, (0, 0, 0, 1)), (.9, (.5, .5, .5, 1))]))
    return m.color(k).pon(rug=.75, espec=.2).m


@guarda
def metal(c="#C9A04A", rug=.32, esc=1.0):
    m = Mat("metal")
    a = m.ruido(1.4 * esc, 6)
    k = m.mezcla(c, "#3A2A14", m.rampa(a, [(.45, (0, 0, 0, 1)), (.85, (.6, .6, .6, 1))]))
    return m.color(k).relieve(m.ruido(8 * esc, 5), .12, .02 / esc).pon(rug=rug, metal=1).m


@guarda
def luz(c="#FFC070", f=6.0):
    return Mat("luz").pon(luz=hexa(c), brillo=f, color=(0, 0, 0, 1)).m


@guarda
def vidrio(c="#2B3A44", rug=.08):
    return Mat("vidrio").pon(color=hexa(c), rug=rug, espec=1.0, metal=.55).m


@guarda
def imagen(ruta, rug=.8, brillo=0.0):
    m = Mat("imagen")
    t = m.nodo("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(ruta), check_existing=True)
    m.color(t.outputs["Color"])
    if brillo:
        m.une(t.outputs["Color"], m.b.inputs["Emission Color"]); m.pon(brillo=brillo)
    return m.pon(rug=rug).m


# ---------------------------------------------------------------- geometría acumulada por material
class Obra:
    """junta polígonos por material y crea un solo objeto por cada uno"""

    def __init__(self, col=None):
        self.p = {}
        self.col = col or bpy.context.scene.collection

    def malla(self, vs, fs, mat, suave=False):
        v, f = self.p.setdefault((mat.name, suave), ([], []))
        n = len(v)
        v.extend(vs); f.extend([tuple(i + n for i in c) for c in fs])

    def cierra(self):
        for (nm, sv), (v, f) in self.p.items():
            me = bpy.data.meshes.new(nm); me.from_pydata(v, [], f); me.validate(); me.update()
            if sv:
                me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.materials.append(bpy.data.materials[nm])
            o = bpy.data.objects.new(nm, me); self.col.objects.link(o)
        self.p = {}

    # --- sólidos. (x,y) es el centro de la base, z su cota; g es el giro en radianes
    def tronco(self, x, y, z, a, b, h, mat, a2=None, b2=None, g=0.0, dx=0, dy=0):
        """prisma o talud: base a×b y remate a2×b2"""
        a2 = a if a2 is None else a2; b2 = b if b2 is None else b2
        c, s = math.cos(g), math.sin(g)
        self.k = (getattr(self, 'k', 0) * 5 + 3) % 11; h = h + .0015 * self.k * (1 + h * .2)  # evita caras coplanares
        vs = []
        for (w, d, zz, ox, oy) in ((a, b, z, 0, 0), (a2, b2, z + h, dx, dy)):
            for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
                px, py = u * w + ox, v * d + oy
                vs.append((x + c * px - s * py, y + s * px + c * py, zz))
        self.malla(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)

    caja = tronco

    def cil(self, x, y, z, r, h, mat, r2=None, n=32, suave=True, g=0.0, tapa=True):
        r2 = r if r2 is None else r2
        vs = [(x + rr * math.cos(g + 2 * pi * i / n), y + rr * math.sin(g + 2 * pi * i / n), zz) for rr, zz in ((r, z), (r2, z + h)) for i in range(n)]
        self.malla(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, suave)
        if tapa:
            self.malla(vs[n:], [tuple(range(n))], mat)

    def tubo(self, a, b, r, mat, r2=None, n=8):
        """cilindro entre dos puntos cualesquiera"""
        a, b = Vector(a), Vector(b); d = (b - a)
        if d.length < 1e-6: return
        q = d.to_track_quat("Z", "Y"); r2 = r if r2 is None else r2
        vs = []
        for p, rr in ((a, r), (b, r2)):
            for i in range(n):
                vs.append(tuple(p + q @ Vector((rr * math.cos(2 * pi * i / n), rr * math.sin(2 * pi * i / n), 0))))
        self.malla(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], mat, True)

    def esfera(self, x, y, z, r, mat, sx=1, sy=1, sz=1, n=20, m=12, z0=0.0):
        """z0=0 esfera completa; z0=.5 solo la mitad superior (cúpula)"""
        vs, fs = [], []
        for j in range(m + 1):
            t = pi * (1 - (z0 + (1 - z0) * j / m)) if z0 else pi * (1 - j / m)
            for i in range(n):
                p = 2 * pi * i / n
                vs.append((x + sx * r * math.sin(t) * math.cos(p), y + sy * r * math.sin(t) * math.sin(p), z + sz * r * math.cos(t)))
        for j in range(m):
            for i in range(n):
                fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        self.malla(vs, fs, mat, True)

    def giro(self, x, y, z, perfil, mat, n=32, suave=True, ang=2 * pi, g0=0.0):
        """sólido de revolución a partir de [(radio, altura), …]"""
        vs, fs = [], []; m = len(perfil); cerrado = abs(ang - 2 * pi) < 1e-6; k = n if cerrado else n + 1
        for i in range(k):
            a = g0 + ang * i / n
            vs += [(x + r * math.cos(a), y + r * math.sin(a), z + h) for r, h in perfil]
        for i in range(n):
            j = (i + 1) % k
            fs += [(i * m + q, j * m + q, j * m + q + 1, i * m + q + 1) for q in range(m - 1)]
        self.malla(vs, fs, mat, suave)

    def prisma(self, pts, z, h, mat):
        """polígono en planta (antihorario) extruido"""
        n = len(pts)
        vs = [(p[0], p[1], z) for p in pts] + [(p[0], p[1], z + h) for p in pts]
        self.malla(vs, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat)

    def perfil_y(self, pts, y, d, mat, x=0, z=0, g=0.0, cx=0, cy=0):
        """silueta en el plano XZ con grosor d en Y: fachadas, frontones, arcos"""
        n = len(pts); c, s = math.cos(g), math.sin(g)
        vs = []
        for yy in (y - d / 2, y + d / 2):
            for p in pts:
                a, b = x + p[0], yy
                vs.append((cx + c * a - s * b, cy + s * a + c * b, z + p[1]))
        self.malla(vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat)

    def arco(self, x, y, z, vano, alto, ancho, d, mat, g=0.0, peralte=1.0, n=14, cx=0, cy=0, lados=.0):
        """muro de `ancho`×`alto` con vano de medio punto centrado"""
        r = vano / 2; imp = alto - r * peralte - max(.25, ancho * .08)
        ext = [(-ancho / 2, 0), (-r, 0), (-r, imp)] + [(-r * math.cos(pi * i / n), imp + r * peralte * math.sin(pi * i / n)) for i in range(1, n)] + [(r, imp), (r, 0), (ancho / 2, 0), (ancho / 2, alto), (-ancho / 2, alto)]
        self.perfil_y(ext, y, d, mat, x, z, g, cx, cy)

    def escalera(self, x, y, z, ancho, largo, alto, mat, g=0.0, n=None, alfarda=None, wa=.8):
        """escalinata que sube hacia +Y local y termina en (x,y); alfardas a los lados"""
        n = n or max(6, min(70, int(alto / .32)))
        c, s = math.cos(g), math.sin(g)
        for i in range(n):
            yy = -largo + largo * (i + .5) / n; prof = largo * (n - i) / n
            py = -prof / 2
            self.tronco(x - s * py, y + c * py, z + alto * i / n, ancho, prof, alto / n, mat, g=g)
        if alfarda:
            for q in (-1, 1):
                px = q * (ancho / 2 + wa / 2)
                pts = [(-largo - wa * .5, 0), (0, 0), (0, alto + wa * .5), (-wa * .6, alto + wa * .5), (-wa * .6, alto + wa * .1)]
                vs = []
                for e in (-wa / 2, wa / 2):
                    for (ly, lz) in pts:
                        vx, vy = px + e, ly
                        vs.append((x + c * vx - s * vy, y + s * vx + c * vy, z + lz))
                m = len(pts)
                self.malla(vs, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], alfarda)

    def techo(self, x, y, z, a, b, h, mat, g=0.0, alero=.6, cumb=.35):
        """techo de cuatro aguas"""
        self.tronco(x, y, z - .15, a + 2 * alero, b + 2 * alero, .18, mat, g=g)
        self.tronco(x, y, z, a + 2 * alero, b + 2 * alero, h, mat, max(.2, a * cumb), .25, g=g)

    def dos_aguas(self, x, y, z, a, b, h, mat, g=0.0, alero=.5):
        A, B = a / 2 + alero, b / 2 + alero; c, s = math.cos(g), math.sin(g)
        L = [(-A, -B, 0), (A, -B, 0), (A, B, 0), (-A, B, 0), (-A, 0, h), (A, 0, h)]
        vs = [(x + c * p - s * q, y + s * p + c * q, z + r) for p, q, r in L]
        vs += [(p, q, r - .2) for p, q, r in vs]
        self.malla(vs, [(0, 1, 5, 4), (2, 3, 4, 5), (7, 6, 10, 11), (9, 8, 11, 10), (0, 6, 7, 1), (2, 8, 9, 3), (0, 4, 10, 6), (4, 3, 9, 10), (1, 7, 11, 5), (5, 11, 8, 2)], mat)

    def tejado_hiladas(self, *a, **k):
        self.dos_aguas(*a, **k)


def talud_tablero(o, x, y, z, a, b, h, mt, mb, marco, g=0.0, prop=.62):
    """cuerpo teotihuacano: talud bajo y tablero remetido con marco"""
    ht = h * (1 - prop); hb = h * prop; f = hb * .17
    o.tronco(x, y, z, a, b, ht, mt, a - ht * .9, b - ht * .9, g=g)
    A, B = a - ht * .5, b - ht * .5
    o.tronco(x, y, z + ht, A - .6 * f, B - .6 * f, hb - .05, mb, g=g)
    o.tronco(x, y, z + ht, A, B, f, marco, g=g)
    o.tronco(x, y, z + ht + hb - f, A, B, f, marco, g=g)
    c, s = math.cos(g), math.sin(g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * (A / 2 - f / 2), sy * (B / 2 - f / 2)
            o.tronco(x + c * px - s * py, y + s * px + c * py, z + ht + f, f, f, hb - 2 * f, marco, g=g)
    return A, B


# ---------------------------------------------------------------- terreno, vegetación y figuras
def rejilla(tam, n, f, mat, col=None, cx=0, cy=0, tamy=None, nombre="terreno"):
    """terreno a partir de una función vectorizada f(x, y) -> z"""
    tamy = tamy or tam
    xs = np.linspace(-tam / 2, tam / 2, n) + cx; ys = np.linspace(-tamy / 2, tamy / 2, n) + cy
    X, Y = np.meshgrid(xs, ys); Z = np.broadcast_to(f(X, Y), X.shape)
    me = bpy.data.meshes.new(nombre)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    i = np.arange(n * n).reshape(n, n)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
    me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    me.materials.append(mat)
    o = bpy.data.objects.new(nombre, me); (col or bpy.context.scene.collection).objects.link(o)
    return o


_rng = np.random.default_rng(7)
_tab = _rng.random((256, 256)).astype(np.float32)


def ruido2(x, y, oct=4):
    """ruido de valor con octavas, 0..1"""
    s = 0; a = 1; t = 0
    for _ in range(oct):
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        g = lambda i, j: _tab[(yi + j) & 255, (xi + i) & 255]
        s = s + a * ((g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy)
        t += a; a *= .5; x, y = x * 2.03 + 17, y * 2.03 + 5
    return s / t


def cerros(llano, alto, escala, sem=0, fuera=1.0):
    """llanura central rodeada de cerros"""
    def f(X, Y):
        r = np.hypot(X, Y)
        k = np.clip((r - llano) / (llano * 1.2 * fuera), 0, 1) ** 1.5
        n = ruido2(X / escala + 31 + sem * 7, Y / escala + 11 + sem * 3, 6)
        return k * alto * (np.maximum(n - .3, 0) * 1.9) ** 1.3 - .05
    return f


def _objeto(nombre, partes, suave=True):
    """malla suelta con varios materiales para usarla como instancia"""
    vs, fs, mi, mats = [], [], [], []
    for v, f, m in partes:
        if m not in mats: mats.append(m)
        n = len(vs); vs += v; fs += [tuple(i + n for i in c) for c in f]; mi += [mats.index(m)] * len(f)
    me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], fs); me.update()
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", [suave] * len(fs))
    return me


class _Suelta(Obra):
    def __init__(self): self.p = {}
    def partes(self): return [(v, f, bpy.data.materials[k[0]]) for k, (v, f) in self.p.items()]


_protos = {}


def arbol(tipo="fronda", sem=0):
    """fronda, cipres, maguey, nopal, palma, tule, maiz, organo, pino"""
    ll = (tipo, sem)
    if ll in _protos: return _protos[ll]
    r = random.Random(sem * 97 + len(tipo)); o = _Suelta()
    tr = madera("#5A4630", "#2F2216")
    def hojas(cx, cy, cz, rad, n, t, m, aplana=.8):
        vs, fs = [], []
        for _ in range(n):
            u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * rad * (r.random() ** .33)
            p = Vector((cx + u.x, cy + u.y, cz + u.z * aplana))
            a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .6))).normalized() * t
            b = a.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized() * t * .6
            i = len(vs); vs += [tuple(p - a), tuple(p + b), tuple(p + a), tuple(p - b)]; fs.append((i, i + 1, i + 2, i + 3))
        o.malla(vs, fs, m)
    if tipo in ("fronda", "seco"):
        h = r.uniform(3.2, 4.5); o.tubo((0, 0, -.3), (r.uniform(-.3, .3), 0, h), .28, tr, .16)
        g = hoja("#5B7434", "#33491D") if tipo == "fronda" else hoja("#8C8347", "#66602F")
        for k in range(6):
            a = 2 * pi * k / 6 + r.random(); d = r.uniform(.8, 1.7)
            p = (d * math.cos(a), d * math.sin(a), h + r.uniform(-.2, 1.5))
            o.tubo((0, 0, h * .7), p, .1, tr, .04, 5); hojas(*p, r.uniform(1.1, 1.6), 330, .19, g)
        hojas(0, 0, h + 1.3, 1.5, 350, .19, g)
    elif tipo in ("cipres", "pino"):
        h = r.uniform(7, 9); o.tubo((0, 0, -.3), (0, 0, h * .9), .22, tr, .05); g = hoja("#36502A", "#1F3218")
        for k in range(16):
            t = k / 15; rr = (1.1 if tipo == "cipres" else 2.2) * (1 - t) ** (.7 if tipo == "cipres" else 1) + .12
            hojas(0, 0, .9 + t * (h - 1), rr, int(130 * (1 - t * .7)), .17, g, .5)
    elif tipo == "maguey":
        g = liso("#6F8B72", .6)
        for k in range(26):
            a = k * 2.4; e = .35 + .9 * (k / 26); L = 1.5 - .4 * (k / 26)
            c, s = math.cos(a), math.sin(a); w = .13
            pts = [(0, w * .7, 0), (L * .5 * math.cos(e), w, L * .55 * math.sin(e) + .1), (L * math.cos(e), .01, L * math.sin(e))]
            vs = []
            for d, w2, z in pts: vs += [(c * d - s * w2, s * d + c * w2, z), (c * d + s * w2, s * d - c * w2, z)]
            o.malla(vs, [(0, 1, 3, 2), (2, 3, 5, 4)], g)
    elif tipo == "hortaliza":
        g = hoja("#6F8F45", "#4A6A2C")
        for k in range(16):
            a = k * 2.4; e = .25 + 1.0 * (k / 16); L = .36 - .012 * k; c, s = math.cos(a), math.sin(a); vs = []
            for d, w, z in ((.02, .03, 0), (L * .5 * math.cos(e), .11, L * .6 * math.sin(e)), (L * .85 * math.cos(e), .1, L * .95 * math.sin(e)), (L * math.cos(e), .02, L * .95 * math.sin(e))): vs += [(c * d - s * w, s * d + c * w, z + .02), (c * d, s * d, z), (c * d + s * w, s * d - c * w, z + .02)]
            o.malla(vs, [(q * 3 + j, q * 3 + 3 + j, q * 3 + 4 + j, q * 3 + 1 + j) for q in range(3) for j in range(2)], g, True)
    elif tipo == "nopal":
        g = liso("#5E7F3E", .7)
        def penca(x, y, z, a, t, niv):
            o.esfera(x, y, z + t * .5, t * .5, g, .72 * abs(math.cos(a)) + .16, .72 * abs(math.sin(a)) + .16, 1.05, 10, 7)
            if niv:
                for q in (-1, 1): penca(x + q * t * .3 * math.cos(a), y + q * t * .3 * math.sin(a), z + t * .82, a + r.uniform(-.8, .8), t * .8, niv - 1)
        penca(0, 0, 0, r.random() * 3, .7, 3)
    elif tipo == "palma":
        h = r.uniform(6, 9); o.tubo((0, 0, -.3), (.4, 0, h), .2, tr, .13); g = hoja("#5C7A35", "#3A5322")
        for k in range(18):
            a = k * 2.4; L = r.uniform(2.2, 2.9); c, s = math.cos(a), math.sin(a); e = r.uniform(-.2, .9); vs, fs = [], []
            for q in range(7):
                t = q / 6; d = L * t; z = h + math.sin(e) * L * t - 1.6 * t * t * (1 - .3 * e); w = .34 * math.sin(pi * min(1, t * .9 + .12))
                vs += [(.4 + c * d - s * w, s * d + c * w, z - w * .5), (.4 + c * d, s * d, z), (.4 + c * d + s * w, s * d - c * w, z - w * .5)]
                if q: i = q * 3; fs += [(i - 3, i - 2, i + 1, i), (i - 2, i - 1, i + 2, i + 1)]
            o.malla(vs, fs, g)
    elif tipo in ("tule", "maiz"):
        alto = 2.0 if tipo == "maiz" else 1.7; g = hoja("#7F9440", "#566B28") if tipo == "maiz" else hoja("#8E9448", "#5F6A2C")
        for q in range(3 if tipo == "maiz" else 9):
            x, y = r.uniform(-.35, .35), r.uniform(-.35, .35)
            o.tubo((x, y, 0), (x + r.uniform(-.1, .1), y, alto), .03, g, .012, 5)
            for k in range(7 if tipo == "maiz" else 2):
                a = r.random() * 2 * pi; z = alto * (.2 + .1 * k); c, s = math.cos(a), math.sin(a); L = r.uniform(.5, .8)
                vs = [(x - s * .04, y + c * .04, z), (x + s * .04, y - c * .04, z), (x + c * L * .5 - s * .05, y + s * L * .5 + c * .05, z + .28), (x + c * L * .5 + s * .05, y + s * L * .5 - c * .05, z + .28), (x + c * L, y + s * L, z + .02)]
                o.malla(vs, [(0, 1, 3, 2), (2, 3, 4)], g)
            if tipo == "maiz": o.tubo((x, y, alto), (x, y, alto + .3), .05, paja(), .01, 5)
    elif tipo == "organo":
        g = liso("#4F6B3C", .8)
        for k in range(7):
            x, y = r.uniform(-.7, .7), r.uniform(-.7, .7); h = r.uniform(2.5, 4.8); o.cil(x, y, 0, .16, h, g, .13, 9); o.esfera(x, y, h, .13, g, n=9, m=6)
    me = _objeto(f"{tipo}{sem}", o.partes(), tipo in ("nopal", "organo", "maguey"))
    _protos[ll] = me
    return me


TELAS = ["#E7DCC3", "#D9C9A6", "#B5563A", "#7A3B2A", "#C89A4A", "#3E6460", "#E9E2D0", "#8E6B45"]


def figura(tela="#E7DCC3", pose="pie", tocado=None, piel="#7B4B30", falda=None, sem=0, sombrero=False, ropa="tunica"):
    """figura de maqueta, de 1.65 m, sin rasgos individuales"""
    ll = ("fig", tela, pose, tocado, falda, sem, sombrero, piel, ropa)
    if ll in _protos: return _protos[ll]
    r = random.Random(sem); o = _Suelta(); p = liso(piel, .6, var=.1); t = liso(tela, .9, var=.3, esc=3); f = liso(falda or tela, .9, var=.3, esc=3); pelo = liso("#17110D", .7)
    paso = {"pie": .06, "anda": .24, "carga": .2, "sienta": 0}[pose]; z0 = 0
    vest = ropa in ("traje", "falda"); calza = liso("#EDE6D6" if tela in ("#F1EBDD", "#EAE2D0") else "#211D1C", .8)
    if pose == "sienta" and ropa == "traje":  # pantalón, zapatos y faldón del saco
        z0 = -.55; o.giro(0, .02, .0, [(.2, 0), (.215, .1), (.2, .3), (.18, .38)], t, 12)
        for q in (-1, 1): o.tubo((q * .1, .02, .09), (q * .13, -.43, .1), .095, calza, .075); o.tubo((q * .13, -.43, .1), (q * .13, -.4, -.4), .075, calza, .055); o.esfera(q * .13, -.46, -.42, .07, liso("#14100E", .4), .75, 1.6, .6, 8, 5)
    elif pose == "sienta":
        o.giro(0, 0, 0, [(.36, 0), (.38, .12), (.27, .3), (.2, .36)], f, 12); z0 = -.55
        for q in (-1, 1): o.tubo((q * .17, .02, .22), (q * .2, -.36, .24), .085, f, .07)
    else:
        pp = p if ropa == "tunica" else calza
        for q in (-1, 1): o.tubo((q * .1, q * paso, .03), (q * .09, 0, .82), .055 if ropa == "tunica" else .075, pp, .085 if ropa == "tunica" else .1); o.esfera(q * .1, q * paso - .05, .04, .07, liso("#14100E", .4) if vest and tela not in ("#F1EBDD", "#EAE2D0") else p, .8, 1.5, .6, 8, 5)
        largo = .38 if falda is None else .12
        if ropa == "falda": o.giro(0, 0, 0, [(.38, .02), (.33, .3), (.24, .7), (.15, 1.0)], f, 14)
        elif ropa == "traje": o.giro(0, 0, 0, [(.215, .66), (.2, .82), (.17, .98)], t, 12)
        else: o.giro(0, 0, 0, [(.25 if falda is None else .3, largo), (.23, .6), (.165, .95)], f, 12)
    o.giro(0, 0, z0, [(.17, .9), (.185, 1.1), (.215, 1.32), (.14, 1.43), (.06, 1.47)], t, 12)
    ab = r.uniform(.05, .2)
    for q in (-1, 1):
        if pose == "carga": cod, man = (q * .3, -.12, 1.15 + z0), (q * .16, -.2, 1.42 + z0)
        elif pose == "sienta": cod, man = (q * .3, -.1, 1.08 + z0), (q * .12, -.34, 1.0 + z0)
        else: cod, man = (q * .28, q * -paso * .5, 1.1 + z0), (q * (.24 + ab), -.12 - q * paso, .88 + z0)
        if vest: o.esfera(q * .19, 0, 1.35 + z0, .078, t, n=10, m=6); o.tubo((q * .2, 0, 1.36 + z0), cod, .068, t, .058); o.esfera(*cod, .058, t, n=8, m=5); pu = tuple(c + (m - c) * .84 for c, m in zip(cod, man)); o.tubo(cod, pu, .056, t, .047); o.tubo(pu, man, .042, liso("#EFE8DA", .8), .038)
        else: o.tubo((q * .2, 0, 1.36 + z0), cod, .055, t if r.random() < .5 else p, .047); o.tubo(cod, man, .045, p, .035)
        o.esfera(*man, .045, p, n=8, m=5)
    o.tubo((0, 0, 1.42 + z0), (0, 0, 1.52 + z0), .05, p); o.esfera(0, -.01, 1.6 + z0, .105, p, .9, 1, 1.15, 12, 8); o.esfera(0, .02, 1.63 + z0, .112, pelo, .93, 1, 1.05, 12, 8)
    if ropa == "traje": o.giro(0, 0, z0, [(.072, 1.41), (.066, 1.47)], liso("#EFE8DA", .8), 10); o.malla([(-.075, -.152, 1.425 + z0), (.075, -.152, 1.425 + z0), (-.05, -.226, 1.33 + z0), (.05, -.226, 1.33 + z0), (0, -.214, 1.18 + z0)], [(0, 2, 3, 1), (2, 4, 3)], liso("#EFE8DA", .8)); o.esfera(0, -.115, 1.43 + z0, .035, liso("#1B1716", .6), 1.3, .7, .8, 8, 5)
    if tocado:
        for k in range(9):
            a = pi * (k / 8) ; o.tubo((.08 * math.cos(a), .05, 1.68 + z0), (.34 * math.cos(a), .1, 1.72 + .34 * math.sin(a) + z0), .03, liso(tocado, .6), .045, 5)
    if sombrero: o.cil(0, 0, 1.68 + z0, .27, .03, paja("#CDB57C", "#8E7440"), n=16); o.cil(0, 0, 1.7 + z0, .11, .15, paja("#CDB57C", "#8E7440"), .07, 12)
    if pose == "carga": o.esfera(0, .3, 1.25 + z0, .28, paja("#B79A5C", "#7A6234"), .9, .8, 1.2, 10, 8)
    me = _objeto("figura", o.partes()); _protos[ll] = me
    return me


def pon(me, x, y, z=0, esc=1.0, g=0.0, col=None, ex=0.0):
    ob = bpy.data.objects.new(me.name, me); ob.location = (x, y, z); ob.scale = (esc,) * 3; ob.rotation_euler = (ex, 0, g)
    (col or bpy.context.scene.collection).objects.link(ob)
    return ob


def bosque(n, dentro, tipos=("fronda",), z=lambda x, y: 0.0, esc=(.8, 1.4), sem=1, col=None, var=5):
    """reparte vegetación en los puntos que acepta `dentro()` -> (x, y) | None"""
    r = random.Random(sem); k = 0; i = 0
    while k < n and i < n * 12:
        i += 1; p = dentro(r)
        if p is None: continue
        t = tipos[int(r.random() * len(tipos))]
        pon(arbol(t, int(r.random() * var)), p[0], p[1], float(z(np.float64(p[0]), np.float64(p[1]))), r.uniform(*esc), r.random() * 6.3, col); k += 1


def gente(n, lugar, telas=TELAS, sem=3, col=None, z=lambda x, y: 0.0, poses=("pie", "anda", "anda", "carga"), tocados=0.0, falda=True, sombrero=0.0, piel="#7B4B30", mira=None, ropas=("tunica",)):
    r = random.Random(sem); k = i = 0
    while k < n and i < n * 12:
        i += 1; p = lugar(r)
        if p is None: continue
        t = r.choice(telas); po = r.choice(poses); fa = r.choice(telas) if falda and r.random() < .45 else None
        me = figura(t, po, r.choice(["#3F7F62", "#B5563A", "#C89A4A"]) if r.random() < tocados else None, piel, fa, r.randrange(3), r.random() < sombrero, r.choice(ropas))
        g = r.random() * 6.3 if mira is None else math.atan2(mira[1] - p[1], mira[0] - p[0]) + pi / 2 + r.uniform(-.4, .4)
        pon(me, p[0], p[1], float(z(np.float64(p[0]), np.float64(p[1]))), r.uniform(.94, 1.05), g, col); k += 1


def anillo(r0, r1, cx=0, cy=0, evita=()):
    def f(r):
        a = r.random() * 2 * pi; d = math.sqrt(r.uniform(r0 * r0, r1 * r1)); x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        return None if any(abs(x - e[0]) < e[2] / 2 and abs(y - e[1]) < e[3] / 2 for e in evita) else (x, y)
    return f


def rect(x0, x1, y0, y1, evita=()):
    def f(r):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        return None if any(abs(x - e[0]) < e[2] / 2 and abs(y - e[1]) < e[3] / 2 for e in evita) else (x, y)
    return f


# ---------------------------------------------------------------- cielo, sol y render
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear(); _protos.clear()


def coleccion(nombre):
    c = bpy.data.collections.new(nombre); bpy.context.scene.collection.children.link(c); return c


def cielo(alto=35, giro=140, fuerza=.16, nubes=.5, sol=4.2, color_sol="#FFEFD9", cenit="#4F7FA8", horizonte="#E6D3B0", difuso=1.0):
    """sol direccional y bóveda de color con nubes procedurales. `giro` es el acimut del sol desde el norte, en grados"""
    s = bpy.context.scene; w = bpy.data.worlds.new("cielo"); s.world = w; w.use_nodes = True; t = w.node_tree; n = t.nodes; bg = n["Background"]
    L = t.links.new
    geo = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Generated"], sp.inputs[0])
    rp = n.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position, e[0].color = 0.0, hexa(horizonte); e[1].position, e[1].color = .55, hexa(cenit)
    L(sp.outputs[2], rp.inputs[0])
    if nubes:
        mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = .04; L(sp.outputs[2], mx.inputs[0])
        dv = n.new("ShaderNodeVectorMath"); dv.operation = "DIVIDE"; cm = n.new("ShaderNodeCombineXYZ")
        for i in range(3): L(mx.outputs[0], cm.inputs[i])
        L(geo.outputs["Generated"], dv.inputs[0]); L(cm.outputs[0], dv.inputs[1])
        ns = n.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .8; ns.inputs["Detail"].default_value = 8; ns.inputs["Distortion"].default_value = .4; L(dv.outputs[0], ns.inputs["Vector"])
        r2 = n.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = .72 - nubes * .4; r2.color_ramp.elements[1].position = .95 - nubes * .3; L(ns.outputs[0], r2.inputs[0])
        mz = n.new("ShaderNodeMix"); mz.data_type = "RGBA"; L(r2.outputs[0], mz.inputs[0]); L(rp.outputs[0], mz.inputs[6]); mz.inputs[7].default_value = hexa("#FFF4E2"); L(mz.outputs[2], bg.inputs[0])
    else:
        L(rp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = fuerza * 6 * difuso
    if sol:
        l = bpy.data.lights.new("sol", "SUN"); l.energy = sol; l.angle = .02; l.color = hexa(color_sol)[:3]; o = bpy.data.objects.new("sol", l); s.collection.objects.link(o)
        a, h = math.radians(giro), math.radians(alto); d = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)))
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def foco(p, a, energia, color="#FFD9A0", tam=1.0, tipo="AREA", ang=60):
    l = bpy.data.lights.new("foco", tipo); l.energy = energia; l.color = hexa(color)[:3]
    if tipo == "AREA": l.size = tam
    else: l.shadow_soft_size = tam
    if tipo == "SPOT": l.spot_size = math.radians(ang); l.spot_blend = .6
    o = bpy.data.objects.new("foco", l); o.location = p
    if a is not None: o.rotation_euler = (Vector(p) - Vector(a)).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o); return o


def _catmull(P, u):
    P = [np.array(p, float) for p in P]; n = len(P) - 1
    if n == 0: return P[0]
    if n == 1: return P[0] + (P[1] - P[0]) * u
    x = min(max(u, 0), 1) * n; i = min(int(x), n - 1); t = x - i
    p1, p2 = P[i], P[i + 1]; p0 = P[i - 1] if i else 2 * p1 - p2; p3 = P[i + 2] if i + 2 <= n else 2 * p2 - p1
    return .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)


def hombre(tela="#2E2A2A", sem=0, pose="pie", sombrero=False, piel="#A9744F", ropa="traje"):
    return figura(tela, pose, None, piel, None, sem, sombrero, ropa)


@guarda
def ventanas(pared="#C9BDA6", vano="#1E262C", ancho=3.2, alto=3.4, junta=.9, rug=.55, brillo=0.0, metalico=0.0):
    """fachada con retícula de vanos: los ladrillos son ventanas y la junta es el muro"""
    m = Mat("ventanas"); t = m.nodo("ShaderNodeTexBrick", {"Scale": 1.0, "Mortar Size": junta / 2, "Brick Width": ancho, "Row Height": alto, "Color1": hexa(vano), "Color2": hexa(vano), "Mortar": hexa(pared), "Mortar Smooth": .02}, offset=0.0, squash=1.0)
    m.une(m.muro(), t.inputs["Vector"]); k = m.mezcla(t.outputs["Color"], "#5B5046", m.rampa(m.ruido(.12, 6), [(.5, (0, 0, 0, 1)), (.9, (.35, .35, .35, 1))])); g = m.nodo("ShaderNodeNewGeometry"); q = m.nodo("ShaderNodeSeparateXYZ"); m.une(g.outputs["Normal"], q.inputs[0]); c = m.nodo("ShaderNodeMath", {1: .5}, operation="GREATER_THAN"); m.une(q.outputs[2], c.inputs[0])
    m.color(m.mezcla(k, "#9A8F80", c.outputs[0])); i = m.nodo("ShaderNodeMapRange", {3: .12, 4: rug + .3}); m.une(t.outputs["Fac"], i.inputs[0]); m.une(i.outputs[0], m.b.inputs["Roughness"]); return m.relieve(t.outputs["Fac"], .5, .12).m


def texto(cad, x, y, z, tam, mat, g=0.0, inclina=pi / 2, grueso=.02, fuente=None, centro=True, col=None):
    c = bpy.data.curves.new("texto", "FONT"); c.body = cad; c.size = tam; c.extrude = grueso
    if fuente: c.font = bpy.data.fonts.load(str(fuente), check_existing=True)
    if centro: c.align_x = "CENTER"
    c.materials.append(mat); o = bpy.data.objects.new("texto", c); o.location = (x, y, z); o.rotation_euler = (inclina, 0, g); (col or bpy.context.scene.collection).objects.link(o); return o


SOBRA = 1.12  # las claves ven un 12 % más de campo que la toma: así el recorrido no descubre esquinas vacías


def graba(toma, ojo, mira, fov=40, claves=3, estados=None, spp=None, lejos=20000, luces=4):
    """rinde las claves de una toma. ojo y mira son listas de puntos; estados = {nombre: [colecciones visibles]}"""
    s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; c = s.cycles
    c.samples = spp or SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = luces; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    r.use_persistent_data = True; r.resolution_x = int(1080 * ESC); r.resolution_y = int(1920 * ESC); r.threads_mode = "AUTO"
    r.image_settings.media_type = "MULTI_LAYER_IMAGE"; r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "32"; r.image_settings.exr_codec = "DWAA"
    bpy.context.view_layer.use_pass_z = True
    cam = s.camera
    if not cam:
        cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); s.collection.objects.link(cam); s.camera = cam
        cd.sensor_fit = "VERTICAL"; cd.clip_start = .05
    cam.data.clip_end = lejos
    fovs = fov if isinstance(fov, (list, tuple)) else [fov]
    d = CLAVES / toma; d.mkdir(parents=True, exist_ok=True)
    us = [i / (claves - 1) for i in range(claves)] if claves > 1 else [0.5]
    ruta = [dict(ojo=_catmull(ojo, i / 100).tolist(), mira=_catmull(mira, i / 100).tolist(), fov=float(_catmull([[f] for f in fovs], i / 100)[0])) for i in range(101)]
    json.dump(dict(sobra=SOBRA, claves=us, estados=list(estados) if estados else [""], ruta=ruta), open(d / "toma.json", "w"))
    todas = {c for v in (estados or {}).values() for c in v}
    for e, vis in (estados or {"": []}).items():
        for col in todas: bpy.data.collections[col].hide_render = col not in vis
        for i, u in enumerate(us):
            f = d / f"{e or 'k'}_{i}.exr"
            if f.exists() and not os.environ.get("REHACE"): continue
            k = ruta[round(u * 100)]; o, m = Vector(k["ojo"]), Vector(k["mira"])
            cam.location = o; cam.rotation_euler = (o - m).to_track_quat("Z", "Y").to_euler(); cam.data.angle = 2 * math.atan(math.tan(math.radians(k["fov"]) / 2) * SOBRA)
            t = time.time(); r.filepath = str(f); bpy.ops.render.render(write_still=True)
            print(f"[{toma}] {e or 'k'}{i} {time.time() - t:.0f}s", flush=True)
