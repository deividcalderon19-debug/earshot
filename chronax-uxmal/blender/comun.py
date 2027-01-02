"""Utilidades comunes de las escenas de Blender: materiales, luz, cámara y salida de fotogramas.

Unidades: metros. X = este, Y = norte, Z = arriba.
"""
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

RAIZ = Path(__file__).resolve().parent.parent
TEX = RAIZ / "modelos" / "texturas"
RENDER = Path(os.environ.get("UXMAL_RENDER", RAIZ / "render"))
FPS = 30
BRUMA = dict(color=(.70, .775, .79), dist=1500.0)


def nueva(muestras=16, mirada="AgX - Medium High Contrast"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples = muestras
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .04
    c.adaptive_min_samples = 6
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "FAST"
    c.denoising_quality = "BALANCED"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 4, 1, 2
    c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 4, 8, 0
    c.use_fast_gi, c.fast_gi_method, c.ao_bounces_render = True, "REPLACE", 1
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3
    c.use_light_tree = False
    r = s.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.use_persistent_data = True
    r.fps = FPS
    r.image_settings.file_format = "PNG"
    r.image_settings.compression = 15
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = mirada
    except TypeError:
        pass
    return s


def imagen(nombre, datos=False):
    i = bpy.data.images.get(nombre) or bpy.data.images.load(str(TEX / nombre))
    i.name = nombre
    if datos:
        i.colorspace_settings.name = "Non-Color"
    return i


class Nodos:
    """Envoltura mínima para escribir grafos de nodos en pocas líneas."""
    def __init__(self, arbol):
        self.t = arbol

    def n(self, tipo, props=None, **entradas):
        x = self.t.nodes.new("ShaderNode" + tipo)
        for k, v in (props or {}).items():
            setattr(x, k, v)
        for k, v in entradas.items():
            self.pon(x.inputs[k.replace("_", " ")] if k.replace("_", " ") in x.inputs else x.inputs[int(k[1:])], v)
        return x

    def pon(self, e, v):
        if hasattr(v, "links"):
            self.t.links.new(v, e)
        else:
            e.default_value = v

    def mate(self, op, a, b=0.0, c=0.0, limita=False):
        x = self.t.nodes.new("ShaderNodeMath")
        x.operation = op
        x.use_clamp = limita
        for e, v in zip(x.inputs, (a, b, c)):
            self.pon(e, v)
        return x.outputs[0]

    def mezcla(self, f, a, b, modo="MIX"):
        x = self.t.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", modo
        self.pon(x.inputs[0], f); self.pon(x.inputs[6], a); self.pon(x.inputs[7], b)
        return x.outputs[2]


def material(nombre, tex=None, escala=4.0, color=None, tinte=None, rug=.9, relieve=1.0, uv=False, bruma=True,
             emision=0.0, recorte=None, gira_z=0.0, brillo=1.0, escala_uv=None, detalle=0.0):
    """Material opaco con textura en proyección de caja (coordenadas de objeto, metros por repetición = escala).

    recorte: función(Nodos, geo) -> salida 0/1 que vuelve transparente la parte seleccionada.
    """
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    N = Nodos(m.node_tree)
    b = m.node_tree.nodes["Principled BSDF"]
    sal = m.node_tree.nodes["Material Output"]
    b.inputs["Roughness"].default_value = rug
    b.inputs["Specular IOR Level"].default_value = .25
    if tex:
        co = N.n("TexCoord").outputs["UV" if uv else "Object"]
        k = 1 if uv else 1 / escala
        mp = N.n("Mapping", Vector=co, Scale=(k, k, k), Rotation=(0, 0, gira_z)).outputs[0]
        ic = N.n("TexImage", dict(image=imagen(tex + "_color.jpg"), projection="FLAT" if uv else "BOX", projection_blend=.15), Vector=mp)
        c = ic.outputs[0]
        if detalle:             # segunda lectura de la textura, más fina, para primeros planos
            m2 = N.n("Mapping", Vector=co, Scale=(k * 6.3,) * 3, Rotation=(.3, .2, .7)).outputs[0]
            i2 = N.n("TexImage", dict(image=imagen(tex + "_color.jpg"), projection="BOX", projection_blend=.15), Vector=m2)
            c = N.mezcla(detalle, c, i2.outputs[0], "OVERLAY")
        if brillo != 1:
            c = N.n("HueSaturation", Color=c, Value=brillo).outputs[0]
        if tinte:
            c = N.mezcla(tinte[1], c, (*tinte[0], 1), "MULTIPLY" if len(tinte) < 3 else tinte[2])
        N.pon(b.inputs["Base Color"], c)
        if relieve:
            inn = N.n("TexImage", dict(image=imagen(tex + "_alto.jpg", True), projection="FLAT" if uv else "BOX", projection_blend=.15), Vector=mp)
            N.pon(b.inputs["Normal"], N.n("Bump", Strength=.55 * relieve, Distance=.03 * (escala_uv or escala) / 4, Height=inn.outputs[0]).outputs[0])
    elif color:
        b.inputs["Base Color"].default_value = (*color, 1)
    salida = b.outputs[0]
    if emision:
        b.inputs["Emission Color"].default_value = (*(color or (1, 1, 1)), 1)
        b.inputs["Emission Strength"].default_value = emision
    if bruma:
        z = N.n("CameraData").outputs["View Distance"]
        f = N.mate("SUBTRACT", 1.0, N.mate("POWER", math.e, N.mate("DIVIDE", N.mate("MULTIPLY", z, -1.0), BRUMA["dist"])))
        f = N.mate("MULTIPLY", f, N.n("LightPath").outputs["Is Camera Ray"])
        em = N.n("Emission", Color=(*BRUMA["color"], 1), Strength=.80)
        salida = N.n("MixShader", _0=f, _1=salida, _2=em.outputs[0]).outputs[0]
    if recorte:
        f = recorte(N, N.n("NewGeometry"))
        salida = N.n("MixShader", _0=f, _1=salida, _2=N.n("BsdfTransparent").outputs[0]).outputs[0]
    N.pon(sal.inputs["Surface"], salida)
    return m


def malla(nombre, verts, caras, mat=None, col=None, suave=False):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, c)) for c in caras])
    me.validate()
    me.update()
    if suave:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat:
        me.materials.append(mat)
    o = bpy.data.objects.new(nombre, me)
    (col or bpy.context.scene.collection).objects.link(o)
    return o


class Bloques:
    """Acumula cajas y prismas en una sola malla (mucho más rápido que un objeto por piedra)."""
    def __init__(self):
        self.v, self.c, self.n = [], [], 0

    def agrega(self, v, c):
        self.v.append(np.asarray(v, float)); self.c += [tuple(i + self.n for i in f) for f in c]; self.n += len(v)

    def caja(self, x0, x1, y0, y1, z0, z1, bisel=0.0, M=None):
        if bisel:       # caja con aristas achaflanadas: tres "cruces" de 8 vértices
            b = min(bisel, (x1 - x0) * .45, (y1 - y0) * .45, (z1 - z0) * .45)
            v = []
            for X, sx in ((x0, 1), (x1, -1)):
                for Y, sy in ((y0, 1), (y1, -1)):
                    for Z, sz in ((z0, 1), (z1, -1)):
                        v += [(X, Y + sy * b, Z + sz * b), (X + sx * b, Y, Z + sz * b), (X + sx * b, Y + sy * b, Z)]
            v = np.array(v)
            centro = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
            idx = lambda i, j, k, e: (i * 4 + j * 2 + k) * 3 + e
            c = [[idx(i, 0, 0, 0), idx(i, 1, 0, 0), idx(i, 1, 1, 0), idx(i, 0, 1, 0)] for i in (0, 1)]
            c += [[idx(0, j, 0, 1), idx(1, j, 0, 1), idx(1, j, 1, 1), idx(0, j, 1, 1)] for j in (0, 1)]
            c += [[idx(0, 0, k, 2), idx(1, 0, k, 2), idx(1, 1, k, 2), idx(0, 1, k, 2)] for k in (0, 1)]
            for j in (0, 1):
                for k in (0, 1): c.append([idx(0, j, k, 1), idx(1, j, k, 1), idx(1, j, k, 2), idx(0, j, k, 2)])
            for i in (0, 1):
                for k in (0, 1): c.append([idx(i, 0, k, 0), idx(i, 1, k, 0), idx(i, 1, k, 2), idx(i, 0, k, 2)])
                for j in (0, 1): c.append([idx(i, j, 0, 0), idx(i, j, 1, 0), idx(i, j, 1, 1), idx(i, j, 0, 1)])
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1): c.append([idx(i, j, k, 0), idx(i, j, k, 1), idx(i, j, k, 2)])
            # orientar las caras hacia fuera
            c2 = []
            for f in c:
                p = v[f]; nrm = np.cross(p[1] - p[0], p[2] - p[0])
                c2.append(tuple(f) if np.dot(nrm, p.mean(0) - centro) > 0 else tuple(f[::-1]))
            c = c2
        else:
            v = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
            c = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if M is not None:
            v = (np.c_[v, np.ones(len(v))] @ np.array(M).T)[:, :3]
        self.agrega(v, c)

    def prisma(self, poli, y0, y1, M=None):
        """Extruye un polígono (x, z) a lo largo de Y."""
        p = np.asarray(poli, float); k = len(p)
        area = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
        if area < 0: p = p[::-1]
        v = np.r_[np.c_[p[:, 0], np.full(k, y0), p[:, 1]], np.c_[p[:, 0], np.full(k, y1), p[:, 1]]]
        c = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]
        if M is not None:
            v = (np.c_[v, np.ones(len(v))] @ np.array(M).T)[:, :3]
        self.agrega(v, c)

    def cilindro(self, centro, r, z0, z1, n=14, r1=None, M=None, tapa=True):
        a = np.linspace(0, 2 * np.pi, n, endpoint=False); r1 = r if r1 is None else r1
        v = np.r_[np.c_[centro[0] + r * np.cos(a), centro[1] + r * np.sin(a), np.full(n, z0)],
                  np.c_[centro[0] + r1 * np.cos(a), centro[1] + r1 * np.sin(a), np.full(n, z1)]]
        c = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        if tapa: c += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        if M is not None:
            v = (np.c_[v, np.ones(len(v))] @ np.array(M).T)[:, :3]
        self.agrega(v, c)

    def objeto(self, nombre, mat=None, col=None, suave=False):
        if not self.v: return None
        return malla(nombre, np.concatenate(self.v), self.c, mat, col, suave)


def cielo(sol=(38, 215), fuerza=.9, energia=4.2, color_sol=(1, .93, .80), angulo=.9, giro=0.0, tinte=None):
    """Cielo con nubes y sol. sol = (altura, acimut) en grados; acimut desde el norte, en sentido horario."""
    s = bpy.context.scene
    w = bpy.data.worlds.new("Cielo"); s.world = w; w.use_nodes = True
    w.light_settings.distance = 8
    N = Nodos(w.node_tree); bg = w.node_tree.nodes["Background"]
    mp = N.n("Mapping", Vector=N.n("TexCoord").outputs["Generated"], Rotation=(0, 0, math.radians(giro))).outputs[0]
    im = N.n("TexEnvironment", dict(image=imagen("cielo.jpg")), Vector=mp).outputs[0]
    if tinte: im = N.mezcla(tinte[1], im, (*tinte[0], 1))
    N.pon(bg.inputs[0], im); bg.inputs[1].default_value = fuerza
    w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 256
    L = bpy.data.lights.new("Sol", "SUN"); L.energy = energia; L.angle = math.radians(angulo); L.color = color_sol
    o = bpy.data.objects.new("Sol", L); s.collection.objects.link(o)
    al, az = map(math.radians, sol)
    d = Vector((math.sin(az) * math.cos(al), math.cos(az) * math.cos(al), math.sin(al)))
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def camara(lente=35):
    c = bpy.data.cameras.new("Camara"); c.lens = lente; c.sensor_fit = "VERTICAL"; c.sensor_height = 36
    c.clip_start, c.clip_end = .02, 20000
    o = bpy.data.objects.new("Camara", c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    o.rotation_mode = "QUATERNION"
    return o


def mira(cam, pos, obj, balanceo=0.0):
    pos, obj = Vector(pos), Vector(obj)
    cam.location = pos
    q = (obj - pos).to_track_quat("-Z", "Y")
    if balanceo: q = q @ Matrix.Rotation(math.radians(balanceo), 4, "Z").to_quaternion()
    cam.rotation_quaternion = q


def mira_arriba(cam, pos, obj, arriba):
    """Como mira(), con vector vertical propio (sirve para llegar a la vista cenital sin girar)."""
    pos, obj = Vector(pos), Vector(obj); z = (pos - obj).normalized(); x = Vector(arriba).cross(z).normalized(); y = z.cross(x)
    cam.location = pos; cam.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()


suave = lambda t: (lambda x: x * x * (3 - 2 * x))(min(1.0, max(0.0, t)))
suave5 = lambda t: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1.0, max(0.0, t)))
paso = lambda t, a, b: suave((t - a) / (b - a)) if b > a else float(t >= a)
mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)) if hasattr(a, "__len__") else a + (b - a) * t


def trayecto(claves, t):
    """Interpola claves [(t, valor…)] con spline cúbico monótono (Hermite); valor escalar o tupla."""
    T = np.array([k[0] for k in claves], float); V = np.array([np.atleast_1d(k[1]) for k in claves], float)
    t = min(max(t, T[0]), T[-1]); i = min(max(int(np.searchsorted(T, t, "right")) - 1, 0), len(T) - 2)
    d = np.diff(V, axis=0) / np.diff(T)[:, None]; m = np.zeros_like(V)
    for j in range(1, len(T) - 1):
        a, b = d[j - 1], d[j]; h0, h1 = T[j] - T[j - 1], T[j + 1] - T[j]
        w = (2 * h1 + h0, h1 + 2 * h0)
        with np.errstate(divide="ignore", invalid="ignore"):
            m[j] = np.where(a * b > 0, (w[0] + w[1]) / (w[0] / a + w[1] / b), 0)
    h = T[i + 1] - T[i]; u = (t - T[i]) / h
    r = (2*u**3-3*u**2+1)*V[i] + (u**3-2*u**2+u)*h*m[i] + (-2*u**3+3*u**2)*V[i+1] + (u**3-u**2)*h*m[i+1]
    return tuple(r) if len(r) > 1 else float(r[0])


def copa(nombre, r, sem, mats, hojas=3200):
    """Copa de árbol: masa interior oscura y miles de láminas de hoja repartidas en lóbulos."""
    rg = np.random.default_rng(sem); nl = 15
    d = rg.normal(size=(nl, 3)); d[:, 2] = abs(d[:, 2]) * .8 - .12; d /= np.linalg.norm(d, axis=1)[:, None]
    cen = d * rg.uniform(.38, .68, (nl, 1)) * (1, 1, .8); rad = rg.uniform(.26, .46, nl)
    k = rg.integers(0, nl, hojas); v = rg.normal(size=(hojas, 3)); v /= np.linalg.norm(v, axis=1)[:, None]
    p = cen[k] + v * (rad[k] * rg.uniform(.82, 1.06, hojas))[:, None]
    nor = v + rg.normal(0, .55, (hojas, 3)) + (0, 0, .35); nor /= np.linalg.norm(nor, axis=1)[:, None]
    u = np.cross(nor, rg.normal(size=(hojas, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(nor, u)
    L = rg.uniform(.045, .095, hojas)[:, None]
    V = np.stack([p - u * L, p + w * L * .55 + nor * L * .12, p + u * L, p - w * L * .55 + nor * L * .12], 1).reshape(-1, 3)
    C = np.arange(hojas * 4).reshape(-1, 4).tolist(); mi = (rg.random(hojas) < .35).astype(int).tolist()
    import bmesh
    bm = bmesh.new()
    for c0, r0 in zip(cen, rad): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r0 * .9, matrix=Matrix.Translation(Vector(c0)))
    bm.verts.ensure_lookup_table(); n0 = len(V); V = np.r_[V, np.array([x.co for x in bm.verts])]
    for f in bm.faces: C.append([n0 + x.index for x in f.verts]); mi.append(2)
    bm.free(); me = bpy.data.meshes.new(nombre); me.from_pydata((V * r).tolist(), [], C)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", mi); me.update()
    return me


def materiales_hoja():
    def h(n, col, **k): return material(n, color=col, rug=.62, **k)
    return [h("Hoja", (.085, .150, .032)), h("Hoja clara", (.165, .215, .050)), h("Fronda interior", (.020, .038, .010))]


def selva(puntos, alturas, sem=5, r=(2.4, 4.6), hojas=3200):
    """Reparte copas instanciadas. puntos: (n, 2); alturas: z del suelo."""
    rg = np.random.default_rng(sem); m = materiales_hoja(); seco = [m[1], material("Hoja seca", color=(.215, .165, .062), rug=.7), m[2]]
    ms = [copa(f"copa{i}", 1, sem + i, seco if i == 6 else m, hojas) for i in range(7)]
    col = bpy.data.collections.new("Selva"); bpy.context.scene.collection.children.link(col)
    for (x, y), z in zip(puntos, alturas):
        k = rg.uniform(*r); o = bpy.data.objects.new("arbol", ms[rg.choice(7, p=[.16, .16, .16, .16, .16, .14, .06])]); col.objects.link(o)
        o.location = (x, y, z + k * rg.uniform(.45, .85)); o.scale = (k, k, k * rg.uniform(.8, 1.1)); o.rotation_euler[2] = rg.uniform(0, 6.28)
    return col


def horizonte(mat_dosel, r0=300, z=3.2, r1=14000):
    """Anillo de dosel hasta el horizonte, para no instanciar árboles lejanos."""
    a = np.linspace(0, 2 * np.pi, 64, endpoint=False); rs = (r0, r0 * 1.5, r0 * 3, r1)
    V = [(r * np.cos(x), r * np.sin(x), z) for r in rs for x in a]; n = 64
    return malla("Dosel lejano", V, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(3) for i in range(n)], mat_dosel)


class Piezas(Bloques):
    """Como Bloques, pero cada sillar queda como objeto independiente (para desarmar el mosaico)."""
    def __init__(self):
        super().__init__(); self.lista = []

    def agrega(self, v, c):
        v = np.asarray(v, float); self.lista.append((v, c))

    def objetos(self, nombre, mat):
        R = []
        for i, (v, c) in enumerate(self.lista):
            cen = (v.min(0) + v.max(0)) / 2; o = malla(f"{nombre} {i:03d}", v - cen, c, mat); o.location = cen; R.append(o)
        return R


def proyecta(cam, p):
    """Posición en pantalla (px, px, profundidad) de un punto del mundo."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene; bpy.context.view_layer.update()
    v = world_to_camera_view(s, cam, Vector(p))
    return [round(v.x * 1080, 2), round((1 - v.y) * 1920, 2), round(v.z, 3)]


def argumentos():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--toma"); p.add_argument("--cuadros", help="a:b[:paso] o lista 1,20,40")
    p.add_argument("--muestras", type=int); p.add_argument("--escala", type=int, default=100)
    p.add_argument("--salida"); p.add_argument("--guardar", action="store_true", help="escribe .blend y .glb en modelos/")
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    return p.parse_args(a)


def rinde(toma, n, cuadro, a, marcas=None):
    """Renderiza la toma. cuadro(i, t) coloca cámara y animación; marcas(i, t) devuelve puntos 2D para rótulos."""
    s = bpy.context.scene; s.render.resolution_percentage = a.escala
    if a.muestras: s.cycles.samples = a.muestras
    d = Path(a.salida) if a.salida else RENDER / toma; d.mkdir(parents=True, exist_ok=True)
    if a.cuadros and ":" in a.cuadros:
        v = [int(x) for x in a.cuadros.split(":")]; lista = range(v[0], min(v[1], n), v[2] if len(v) > 2 else 1)
    elif a.cuadros: lista = [int(x) for x in a.cuadros.split(",")]
    else: lista = range(n)
    if marcas and not a.salida:
        M = []
        for i in range(n): cuadro(i, i / FPS); M.append(marcas(i, i / FPS))
        (d / "marcas.json").write_text(json.dumps(M))
    for i in lista:
        f = d / f"{i:04d}.png"
        if f.exists() and not a.salida: continue
        t0 = time.time(); cuadro(i, i / FPS); s.render.filepath = str(f) + ".tmp.png"; bpy.ops.render.render(write_still=True)
        os.replace(str(f) + ".tmp.png", f); print(f"CUADRO {toma} {i}/{n} {time.time() - t0:.1f}s", flush=True)


def _para_glb():
    """glTF no admite proyección de caja ni relieve por altura: se generan coordenadas UV en metros y se simplifican los materiales."""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t = m.node_tree; p = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None); s = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None); mar = m.name.split(".")[0]
        if mar in ("Gota", "Gotas", "Escorrentía", "Corona", "Superficie", "Agua en corte", "Agua del chorro") or p is None:
            t.nodes.clear(); p = t.nodes.new("ShaderNodeBsdfPrincipled"); s = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(p.outputs[0], s.inputs[0])
            p.inputs["Base Color"].default_value = (.24, .56, .58, 1); p.inputs["Alpha"].default_value = .62; p.inputs["Roughness"].default_value = .08; continue
        for l in list(p.inputs["Normal"].links): t.links.remove(l)
        t.links.new(p.outputs[0], s.inputs["Surface"])          # sin la bruma ni los recortes del render
    for me in bpy.data.meshes:
        if me.uv_layers or not len(me.polygons): continue
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); iv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", iv)
        n = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", n); k = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", k); e = np.repeat(np.abs(n.reshape(-1, 3)).argmax(1), k); q = co[iv]
        uv = np.where((e == 0)[:, None], q[:, [1, 2]], np.where((e == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]])); me.uv_layers.new(name="UV").data.foreach_set("uv", uv.astype(np.float32).ravel())


def guarda(nombre):
    """Escribe el .blend (con texturas en modelos/texturas) y un .glb sin vegetación, para abrirlo en visores y navegadores."""
    d = RAIZ / "modelos"; d.mkdir(exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.make_paths_absolute()
    bpy.ops.wm.save_as_mainfile(filepath=str(d / f"{nombre}.blend"), compress=True, relative_remap=True)
    bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    fuera = {o.name for c_ in bpy.data.collections if c_.name.startswith("Selva") for o in c_.all_objects} | {o.name for o in bpy.data.objects if o.type == "MESH" and any(x and x.name.split(".")[0] in ("h0", "h1", "h2") for x in o.data.materials) or nombre == "chultun" and o.name.startswith(("Terreno", "Cuello frontal"))}
    for o in bpy.context.view_layer.objects: o.select_set(o.type == "MESH" and not o.hide_render and o.name not in fuera and max(o.dimensions) < 260)
    if not nombre.startswith(("mapa", "relieve")): _para_glb()
    try: bpy.ops.export_scene.gltf(filepath=str(d / f"{nombre}.glb"), use_selection=True, export_apply=True, export_image_format="JPEG", export_jpeg_quality=70, export_draco_mesh_compression_enable=nombre in ("mapa_mexico", "relieve_puuc"), export_animations=False)
    except Exception as e: print("GLB no exportado:", e)
