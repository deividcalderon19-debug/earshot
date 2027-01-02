"""Modelo métrico del Círculo 2 (La Iguana) y del Juego de Pelota 1 de Los Guachimontones.

Unidades: metros. Origen en el centro del altar, sobre el piso del patio. X = este, Y = norte.

Medidas publicadas: conjunto de 115 m, altar de 38.5 m de diámetro y 10 m de alto, diez plataformas, tres de ellas
compartidas con el Juego de Pelota 1 (Muñiz García y Sumano Ortega 2025: 11); cuerpos de 13 y 4 escalones, centros y
esquinas de las plataformas cada 18 grados (Flores Núñez 2025: 32, 38-39 y fig. 4); juego de pelota de 111 m en total y unos 90 m
de cancha interior (guía del INAH). El ancho de cada plataforma, el descanso y las alturas menores se estimaron sobre el
plano y las vistas aéreas; no son medidas de levantamiento.
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comun import *
sys.path.insert(0, str(RAIZ / "scripts"))
from geometria import *
from geometria import AZ, AZ_JP, JP, U, V, HE, BORD
from PIL import Image
from scipy.ndimage import gaussian_filter

# ---------- geometría: scripts/geometria.py ----------
# ---------- instancias con nodos de geometría ----------
def instancia(nombre, P, Rz, S, I, modelos, inclina=None):
    P = np.asarray(P, np.float32); n = len(P); me = bpy.data.meshes.new(nombre); me.vertices.add(n); me.vertices.foreach_set("co", P.ravel()); rot = np.zeros((n, 3), np.float32); rot[:, 2] = Rz
    if inclina is not None: rot[:, :2] = inclina
    for k, t, v in (("giro", "FLOAT_VECTOR", rot), ("talla", "FLOAT_VECTOR", np.asarray(S, np.float32)), ("cual", "INT", np.asarray(I, np.int32))):
        a = me.attributes.new(k, t, "POINT"); a.data.foreach_set("vector" if t == "FLOAT_VECTOR" else "value", v.ravel())
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    col = bpy.data.collections.new("Modelos " + nombre)
    for m in modelos: col.objects.link(m)
    g = bpy.data.node_groups.new("Reparte " + nombre, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new; L = g.links.new; ent, sal = N("NodeGroupInput"), N("NodeGroupOutput"); ip = N("GeometryNodeInstanceOnPoints"); ci = N("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = col; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    def at(k, t): q = N("GeometryNodeInputNamedAttribute"); q.data_type = t; q.inputs["Name"].default_value = k; return q.outputs["Attribute"]
    er = N("FunctionNodeEulerToRotation"); L(at("giro", "FLOAT_VECTOR"), er.inputs[0]); L(er.outputs[0], ip.inputs["Rotation"]); L(at("talla", "FLOAT_VECTOR"), ip.inputs["Scale"]); L(at("cual", "INT"), ip.inputs["Instance Index"]); ip.inputs["Pick Instance"].default_value = True
    L(ent.outputs[0], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"]); L(ip.outputs[0], sal.inputs[0]); m = o.modifiers.new("Reparte", "NODES"); m.node_group = g
    return o


class Muros:
    """Acumula piedras en hiladas a lo largo de trayectos."""
    def __init__(self, sem=7): self.r = np.random.default_rng(sem); self.P, self.Z, self.S, self.T = [], [], [], []

    def tramo(self, pts, z0, alto, largo=.42, hondo=.34, hiladas=None, filtro=None):
        pts = np.asarray(pts, float)[:, :2]; d = np.diff(pts, axis=0); l = np.hypot(*d.T); s = np.r_[0, np.cumsum(l)]; h = hiladas or max(1, int(round(alto / .30))); hz = alto / h
        for j in range(h):
            x = -self.r.random() * largo; 
            while x < s[-1]:
                w = largo * self.r.uniform(.62, 1.45); c = min(max(x + w / 2, 0), s[-1]); i = min(int(np.searchsorted(s, c, "right")) - 1, len(l) - 1); q = pts[i] + d[i] * (c - s[i]) / l[i]; x += w * .97
                if filtro and not filtro(q): continue
                nor = np.array([d[i][1], -d[i][0]]) / l[i]; q = q + nor * self.r.normal(0, .025); hh = hz * self.r.uniform(.98, 1.32)
                self.P.append((*q, z0 + hz * (j + .5) + self.r.normal(0, .012))); self.Z.append(math.atan2(d[i][1], d[i][0]) + self.r.normal(0, .07)); self.S.append((w * 1.04, hondo * self.r.uniform(.8, 1.2), hh)); self.T.append(self.r.normal(0, .06, 2))

    def circulo(self, r, z0, alto, **k): a = np.linspace(0, 2 * np.pi, max(48, int(r * 14)) + 1); self.tramo(np.c_[r * np.cos(a), r * np.sin(a)], z0, alto, **k)

    def objeto(self, mat, nombre="Piedras"): return instancia(nombre, self.P, self.Z, self.S, self.r.integers(0, 18, len(self.P)), piedras(mat), self.T)


def piedras(mat, n=18):
    """Piedras volcánicas: envolventes convexas irregulares con aristas gastadas."""
    import bmesh
    R = []; rg = np.random.default_rng(17)
    for k in range(n):
        bm = bmesh.new(); p = rg.uniform(3.5, 7)
        for _ in range(34): x = rg.normal(size=3); x = x / (np.abs(x) ** p).sum() ** (1 / p) * rg.uniform(.86, 1.04); bm.verts.new(x * .5)
        r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in {*r["geom_interior"], *r["geom_unused"]} if isinstance(v, bmesh.types.BMVert)], context="VERTS")
        bmesh.ops.dissolve_limit(bm, angle_limit=.30, verts=bm.verts, edges=bm.edges); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.045, segments=2, profile=.6, affect="EDGES", clamp_overlap=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        me = bpy.data.meshes.new(f"piedra{k:02d}"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat); R.append(bpy.data.objects.new(f"piedra{k:02d}", me))
    return R


# ---------- materiales ----------
def mat_piedra():
    m = material("Basalto", "basalto", .9, relieve=1.5, rug=.92, bruma=False); N = Nodos(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; c = b.inputs["Base Color"].links[0].from_socket
    a = N.n("ObjectInfo").outputs["Random"]; r = m.node_tree.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color = (.85, .78, .70, 1); e[1].color = (2.9, 2.45, 1.95, 1); x = e.new(.5); x.color = (1.75, 1.50, 1.22, 1); N.pon(r.inputs[0], a); N.pon(b.inputs["Base Color"], N.mezcla(1.0, c, r.outputs[0], "MULTIPLY"))
    # cada piedra lee una zona distinta de la textura
    for n in m.node_tree.nodes:
        if n.type == "MAPPING": N.pon(n.inputs["Location"], N.n("CombineXYZ", X=N.mate("MULTIPLY", a, 37.0), Y=N.mate("MULTIPLY", a, 91.0), Z=N.mate("MULTIPLY", a, 13.0)).outputs[0])
    return m


def mat_suelo(nombre, sesgo, escala=.07, tinte=None, bruma=True, paja=.40):
    """Mezcla de tierra y pasto con ruido a varias escalas; sesgo > 0 da más pasto."""
    m = material(nombre, "tierra", 3.2, relieve=1.3, bruma=bruma, rug=.97); N = Nodos(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; c = b.inputs["Base Color"].links[0].from_socket; co = N.n("TexCoord").outputs["Object"]
    capa = lambda t, k, g: N.n("TexImage", dict(image=imagen(t + "_color.jpg"), projection="BOX", projection_blend=.2), Vector=N.n("Mapping", Vector=co, Scale=(k,) * 3, Rotation=(0, 0, g)).outputs[0]).outputs[0]
    c = N.mezcla(.42, c, capa("tierra", .083, 1.1)); p = N.mezcla(.42, capa("pasto", .29, .6), capa("pasto", .061, 1.9)); seco = N.n("HueSaturation", Color=p, Hue=.492, Saturation=.84, Value=.98).outputs[0]; p = N.n("HueSaturation", Color=p, Hue=.535, Saturation=1.08, Value=.66).outputs[0]; c = N.n("HueSaturation", Color=c, Hue=.497, Saturation=1.22, Value=.80).outputs[0]
    r = lambda k, d=5.0: N.n("TexNoise", Vector=co, Scale=k, Detail=d, Roughness=.62).outputs[0]
    p = N.mezcla(N.mate("MULTIPLY", N.mate("SUBTRACT", r(.041), paja), 4.5, limita=True), p, seco)
    f = N.mate("ADD", N.mate("ADD", r(escala, 7.0), sesgo), N.mate("MULTIPLY", N.mate("SUBTRACT", r(.9, 8.0), .5), .55)); f = N.mate("MULTIPLY", N.mate("SUBTRACT", f, .47), 7.0, limita=True); c = N.mezcla(f, c, p)
    v = N.mate("ADD", N.mate("ADD", N.mate("MULTIPLY", r(.11, 3.0), .55), N.mate("MULTIPLY", r(1.7, 8.0), 1.1)), .20); c = N.n("HueSaturation", Color=c, Value=v).outputs[0]
    N.pon(b.inputs["Base Color"], N.mezcla(tinte[1], c, (*tinte[0], 1), "MULTIPLY") if tinte else c); return m


def mat_lejano():
    """Terreno regional: imagen Sentinel-2 con más contraste."""
    m = bpy.data.materials.new("Valles"); m.use_nodes = True; N = Nodos(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; i = bpy.data.images.get("valles_color.jpg") or bpy.data.images.load(str(RAIZ / "datos" / "valles_color.jpg")); i.name = "valles_color.jpg"
    c = N.n("TexImage", dict(image=i, interpolation="Cubic"), Vector=N.n("TexCoord").outputs["UV"]).outputs[0]; c = N.n("HueSaturation", Color=c, Saturation=1.15, Value=.92).outputs[0]; N.pon(b.inputs["Base Color"], c); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    z = N.n("CameraData").outputs["View Distance"]; f = N.mate("SUBTRACT", 1.0, N.mate("POWER", math.e, N.mate("DIVIDE", N.mate("MULTIPLY", z, -1.0), BRUMA["dist"]))); em = N.n("Emission", Color=(*BRUMA["color"], 1), Strength=.85)
    N.pon(m.node_tree.nodes["Material Output"].inputs["Surface"], N.n("MixShader", _0=N.mate("MULTIPLY", f, N.n("LightPath").outputs["Is Camera Ray"]), _1=b.outputs[0], _2=em.outputs[0]).outputs[0]); return m


# ---------- elementos ----------
def torno(nombre, perfil, mat, n=420, sem=3, ruido=.02, filtro=None):
    """Superficie de revolución con irregularidad leve; perfil: lista de (radio, altura)."""
    from mathutils import noise
    V, k = [], len(perfil); A = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for a in A:
        for r, z in perfil: q = noise.noise(Vector((r * math.cos(a) * .8, r * math.sin(a) * .8, sem))); V.append((r * math.cos(a), r * math.sin(a), z + ruido * 2 * q * (r > .1)))
    C = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1) if filtro is None or filtro(perfil[j], A[i])]
    return malla(nombre, V, C, mat, suave=True)


def altar(mu, mats, corte=False):
    """Altar escalonado. corte=True quita la mitad frontal del cuerpo superior para la sección didáctica."""
    E = escalones(); pf = [(R_ALTAR + .05, -.3)]; bordillo = HE * BORD
    for i, (r, z) in enumerate(E):
        r2 = (E[i + 1][0] if i + 1 < N1 else R_SUP if i == N1 - 1 else E[i + 1][0] if i + 1 < N1 + N2 else 0.0); pf += [(r - .16, z), (r - .16, z + bordillo), ((r - .16) * .55 + r2 * .45, z + bordillo + (HE - bordillo) * (.5 if i not in (N1 - 1, N1 + N2 - 1) else .9)), (max(r2 - .1, 0.0) if r2 else 0.0, z + HE)]
        fil = (lambda q: q[1] > -.02) if False else None
        if corte and i >= N1: fil = lambda q: CORTE @ q >= 0
        mu.circulo(r, z, bordillo + .02, hiladas=2, largo=.30, hondo=.32, filtro=fil)
    if corte:
        k = next(j for j, (r, z) in enumerate(pf) if z >= N1 * HE - 1e-6 and r < R_SUP + .1)
        torno("Altar inferior", pf[:k + 1], mats["escalon"]); torno("Altar superior", pf[k:], mats["escalon"], filtro=lambda p, a: CORTE @ np.array([math.cos(a + .0075), math.sin(a + .0075)]) >= 0); return pf[k:]
    return torno("Altar", pf, mats["escalon"])


CORTE = np.array([0.0, 1.0])                                    # normal del plano de corte (se conserva el lado positivo)


def recinto(mu, mats):
    """Patio, banqueta circular y diez plataformas."""
    torno("Patio", [(R_PATIO + .3, 0), (30, .0), (24, .02), (R_ALTAR - .5, .05)], mats["patio"], ruido=.03); mu.circulo(R_PATIO, 0, Z_BANQ + .05, hiladas=2, largo=.46)
    torno("Banqueta", [(R_BANQ + 1.2, -.35), (R_BANQ, Z_BANQ - .12), (R_PATIO + 2, Z_BANQ), (R_PATIO + .12, Z_BANQ), (R_PATIO + .12, -.2)], mats["pasto"], ruido=.03)
    for k in range(1, 11):
        c = np.array(planta(k))[:, :2]; cen = c.mean(0); az = AZ[k - 1]; w = P_ANCHO / 2; r1 = 48.9 if k == 1 else P_R1; B = Bloques(); z1, z2 = 1.18, P_ALTO; g = 1.25
        loc = lambda r, s, z: rad(az, r, s, z)
        # dos cuerpos con una muesca de escalera al centro del frente
        m = 2.1
        def cuerpo(r0, r1_, w_, z0, zt):
            v = [loc(r0, -w_, z0), loc(r0, w_, z0), loc(r1_, w_, z0), loc(r1_, -w_, z0)]; v += [(*p[:2], zt) for p in v]; B.agrega(v, [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
            for a, b in (((r0, -w_), (r0, -m)), ((r0, m), (r0, w_)), ((r0, w_), (r1_, w_)), ((r1_, w_), (r1_, -w_)), ((r1_, -w_), (r0, -w_))): mu.tramo([loc(*a, 0), loc(*b, 0)], z0, zt - z0 + .06, largo=.44, hondo=.38)
        cuerpo(P_R0, r1, w, -.35 if k not in COMPARTIDAS else 0, z1); cuerpo(P_R0 + g, r1 - g, w - g, z1, z2)
        for j in range(4):                                       # escalera frontal
            zt = Z_BANQ + (z2 - Z_BANQ) * (j + 1) / 5; r0 = P_R0 - .75 + j * .5; v = [loc(r0, -m, 0), loc(r0, m, 0), loc(P_R0 + g + .3, m, 0), loc(P_R0 + g + .3, -m, 0)]; v += [(*p[:2], zt) for p in v]; B.agrega(v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)]); mu.tramo([loc(r0, -m, 0), loc(r0, m, 0)], zt - .27, .28, hiladas=1, largo=.5)
        B.objeto(f"Plataforma {k}", mats["pasto"])


def cancha(mu, mats):
    """Juego de Pelota 1: cancha en I cerrada, dos laterales de dos niveles y dos cabezales."""
    j = JP; B = Bloques(); n0 = j["n"]
    def caja(u0, u1, v0, v1, zt, z0=-.4): v = [uv(u0, v0, z0), uv(u1, v0, z0), uv(u1, v1, z0), uv(u0, v1, z0)]; v += [(*p[:2], zt) for p in v]; B.agrega(v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for s in (-1, 1):
        a, b, c = n0 + s * j["pasillo"] / 2, n0 + s * (j["pasillo"] / 2 + 2.3), n0 + s * (j["pasillo"] / 2 + j["lat"])
        caja(j["lat0"], j["lat1"], min(a, c), max(a, c), .5); caja(j["lat0"], j["lat1"], min(b, c), max(b, c), 1.42)
        for v, z, h in ((a, -.1, .66), (b, .5, .98)): mu.tramo([uv(j["lat0"], v), uv(j["lat1"], v)], z, h, largo=.5, hondo=.45)
        for u in (j["lat0"], j["lat1"]): mu.tramo([uv(u, a), uv(u, b)], -.1, .66, largo=.5); mu.tramo([uv(u, b), uv(u, c)], -.1, 1.58, largo=.5)
        mu.tramo([uv(j["lat0"], c), uv(j["lat1"], c)], -.3, 1.78, largo=.5, filtro=lambda q: np.hypot(*q) > R_TOTAL or s > 0)
    w = j["ancho_cab"] / 2
    for u0, u1, ui, ul in ((j["u0"], j["u0"] + j["cab"], j["u0"] + j["cab"], j["lat0"]), (j["u1"] - j["cab"], j["u1"], j["u1"] - j["cab"], j["lat1"])):
        caja(u0, u1, n0 - w * .62, n0 + w * .62, 1.25)
        for a, b in (((ui, -w * .62), (ui, w * .62)), ((u0, -w * .62), (u1, -w * .62)), ((u0, w * .62), (u1, w * .62)), ((u0 if ui == u1 else u1, -w * .62), (u0 if ui == u1 else u1, w * .62))): mu.tramo([uv(a[0], n0 + a[1]), uv(b[0], n0 + b[1])], -.3, 1.62, largo=.5)
        for s in (-1, 1): mu.tramo([uv(ui, n0 + s * w * .96), uv(ul, n0 + s * w * .96)], -.2, .75, largo=.5); mu.tramo([uv(ui, n0 + s * w * .62), uv(ui, n0 + s * w * .96)], -.2, .75, largo=.5)
    B.objeto("Juego de Pelota 1", mats["pasto"])
    q = [(j["lat0"], -5.6), (j["lat1"], -5.6), (j["lat1"], -w * .96), (j["u1"] - j["cab"], -w * .96), (j["u1"] - j["cab"], w * .96), (j["lat1"], w * .96), (j["lat1"], 5.6), (j["lat0"], 5.6), (j["lat0"], w * .96), (j["u0"] + j["cab"], w * .96), (j["u0"] + j["cab"], -w * .96), (j["lat0"], -w * .96)]
    V = [uv(u, n0 + v, -.06) for u, v in q]; malla("Piso de la cancha", V, [(0, 1, 6, 7), (2, 3, 4, 5), (8, 9, 10, 11)], mats["cancha"])


def terreno(mats, lejano=True):
    """Suelo inmediato y relieve regional real (SRTM) alrededor del sitio."""
    g = np.r_[-np.geomspace(700, 72, 34), np.linspace(-68, 84, 78), np.geomspace(88, 700, 34)]; X, Y = np.meshgrid(g, g); from mathutils import noise
    D = RAIZ / "datos"; z = np.load(D / "valles_dem.npy"); geo = json.loads((D / "geo.json").read_text())["valles"]; sx, sy = geo["lugares"]["Guachimontones"]; zs = gaussian_filter(z, 1.2); c0 = float(zs[int(sy / 30), int(sx / 30)])
    def dem(x, y): c = np.clip((sx + x) / 30 - .5, 0, z.shape[1] - 2); f = np.clip((sy - y) / 30 - .5, 0, z.shape[0] - 2); i, j = f.astype(int), c.astype(int); a, b = f - i, c - j; return ((zs[i, j] * (1 - b) + zs[i, j + 1] * b) * (1 - a) + (zs[i + 1, j] * (1 - b) + zs[i + 1, j + 1] * b) * a) - c0
    def mezcla_z(x, y): r = np.hypot(x - 14, y - 10); k = np.clip((r - 105) / 330, 0, 1); k = k * k * (3 - 2 * k); return -.22 + k * (dem(x, y) + .0) - 6 * 0
    global altura; altura = mezcla_z
    Z = mezcla_z(X, Y); Z += np.vectorize(lambda a, b: .10 * noise.noise(Vector((a * .06, b * .06, 1))))(X, Y); Z[np.hypot(X, Y) < R_PATIO + 1] = -.3; n = len(g); idx = np.arange(n * n).reshape(n, n)
    malla("Terreno cercano", np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4), mats["campo"], suave=True)
    if not lejano: return
    p = 2; q = zs[::p, ::p] - c0; h, w = q.shape; x = (np.arange(w) * p + .5) * 30 - sx; y = sy - (np.arange(h) * p + .5) * 30; XX, YY = np.meshgrid(x, y); r = np.hypot(XX, YY); q = np.where(r < 640, q - 25, q); q -= (r / 1000) ** 2 * .0785 * .87   # curvatura terrestre con refracción
    i = np.arange(h * w).reshape(h, w); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).astype(np.int32); me = bpy.data.meshes.new("Valles"); co = np.stack([XX, YY, q], -1).astype(np.float32).ravel(); me.vertices.add(h * w); me.vertices.foreach_set("co", co); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    U_ = np.stack([(XX + sx) / geo["ancho"], 1 - (sy - YY) / geo["alto"]], -1).reshape(-1, 2)[F.ravel()].astype(np.float32); me.uv_layers.new(name="UV").data.foreach_set("uv", U_.ravel()); me.update(calc_edges=True); me.materials.append(mats["lejos"]); bpy.context.scene.collection.objects.link(bpy.data.objects.new("Valles", me))


def arboles(n=2600, sem=5, cerca=True):
    """Arbolado bajo de copa extendida alrededor del conjunto."""
    import bmesh
    rg = np.random.default_rng(sem); hoja = [material(k, color=v, rug=.7, bruma=True) for k, v in (("Hoja a", (.075, .115, .030)), ("Hoja b", (.145, .165, .055)), ("Hoja seca", (.24, .19, .10)))]; tronco = material("Tronco", color=(.10, .075, .055), rug=.95); M = []
    for k in range(7):
        nl = 13; ang = rg.uniform(0, 6.28, nl); rr = np.sqrt(rg.random(nl)) * .78; cen = np.c_[rr * np.cos(ang), rr * np.sin(ang), .95 + rg.uniform(-.16, .20, nl) - rr * .18]; ra = rg.uniform(.22, .40, nl); nh = 5200; j = rg.integers(0, nl, nh); v = rg.normal(size=(nh, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; p = cen[j] + v * (ra[j] * rg.uniform(.55, 1.05, nh))[:, None] * (1, 1, .62)
        nor = v + rg.normal(0, .6, (nh, 3)) + (0, 0, .4); nor /= np.linalg.norm(nor, axis=1)[:, None]; u = np.cross(nor, rg.normal(size=(nh, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(nor, u); L = rg.uniform(.020, .046, nh)[:, None]
        VV = np.stack([p - u * L, p + w * L * .6, p + u * L, p - w * L * .6], 1).reshape(-1, 3); C = np.arange(nh * 4).reshape(-1, 4).tolist(); mi = (rg.random(nh) < .4).astype(int).tolist(); mi = [2 if k == 6 and x else x for x in mi]
        B = Bloques()
        for c in cen[:9]:                                         # ramas desde la cruz del tronco
            a = np.array([0, 0, .42]); d = c - a; e1 = np.cross(d, (0, 0, 1.0)); e1 /= np.linalg.norm(e1) + 1e-9; e2 = np.cross(d, e1); e2 /= np.linalg.norm(e2) + 1e-9; t = np.linspace(0, 2 * np.pi, 5, endpoint=False); ri = lambda q, s: q + s * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2); B.agrega(np.r_[ri(a, .030), ri(a + d * .9, .010)], [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)])
        t = np.linspace(0, 2 * np.pi, 7, endpoint=False); B.agrega(np.r_[np.c_[.060 * np.cos(t), .060 * np.sin(t), np.full(7, -.1)], np.c_[.036 * np.cos(t) + .02, .036 * np.sin(t), np.full(7, .46)]], [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)])
        v2 = np.concatenate(B.v); n0 = len(VV); C += [tuple(x + n0 for x in f) for f in B.c]; mi += [3] * len(B.c); me = bpy.data.meshes.new(f"arbol{k}"); me.from_pydata(np.r_[VV, v2].tolist(), [], C); [me.materials.append(x) for x in (*hoja, tronco)]; me.polygons.foreach_set("material_index", mi); me.update(); M.append(bpy.data.objects.new(f"arbol{k}", me))
    P = []
    while len(P) < n:
        r = 62 + 640 * rg.random() ** 1.6; a = rg.uniform(0, 2 * np.pi); x, y = r * math.cos(a) + 12, r * math.sin(a) + 9; u_, v_ = np.array([x, y]) @ U, np.array([x, y]) @ V
        if np.hypot(x, y) < 66 or (-70 < u_ < 58 and 44 < v_ < 80): continue
        if r < 130 and rg.random() < .55: continue
        P.append((x, y))
    if cerca: P += [rad(AZ[k - 1] + 18, 54 + d)[:2] for k, d in ((3, 3), (5, 2), (6, 5), (8, 3), (9, 4))]   # algunos árboles entre plataformas, como en el sitio actual
    P = np.array(P); z = np.array([float(altura(np.array(x), np.array(y))) for x, y in P]); s = rg.uniform(3.6, 7.4, len(P)); S = np.c_[s, s, s * rg.uniform(.75, 1.05, len(P))]
    return instancia("Arbolado", np.c_[P, z - .1], rg.uniform(0, 6.28, len(P)), S, rg.integers(0, 7, len(P)), M)


def matas(zona, n, sem=9, alto=(.05, .14)):
    """Mechones de pasto seco y verde; zona(rg) devuelve (x, y, z)."""
    rg = np.random.default_rng(sem); mats_ = [material(k, color=v, rug=.8, bruma=False) for k, v in (("Pasto seco", (.42, .33, .16)), ("Pasto verde", (.16, .20, .055)), ("Pasto pajizo", (.30, .27, .11)))]; M = []
    for k in range(6):
        nb = 26; a = rg.uniform(0, 6.28, nb); d = rg.uniform(0, .55, nb); b = np.c_[d * np.cos(a), d * np.sin(a), np.zeros(nb)]; h = rg.uniform(.5, 1.0, nb); g = rg.uniform(0, 6.28, nb); w = np.c_[np.cos(g), np.sin(g), np.zeros(nb)] * .035; t = b + np.c_[np.cos(a) * .35 * h, np.sin(a) * .35 * h, h]; VV = np.stack([b - w, b + w, t], 1).reshape(-1, 3); me = bpy.data.meshes.new(f"mata{k}"); me.from_pydata(VV.tolist(), [], np.arange(nb * 3).reshape(-1, 3).tolist()); me.materials.append(mats_[k % 3]); me.update(); M.append(bpy.data.objects.new(f"mata{k}", me))
    P = np.array([zona(rg) for _ in range(n)]); s = rg.uniform(*alto, n); return instancia("Pasto", P, rg.uniform(0, 6.28, n), np.c_[s * 1.2, s * 1.2, s], rg.integers(0, 6, n), M)


def construye(corte=False, pasto=45000, arbolado=2600, lejano=True):
    mats = dict(escalon=mat_suelo("Huellas", .17, .5, bruma=False), patio=mat_suelo("Tierra del patio", .125, .085, bruma=False), pasto=mat_suelo("Pasto", .24, .16, bruma=False, paja=.28), cancha=mat_suelo("Piso de tierra", -.10, .1, bruma=False), campo=mat_suelo("Campo", .12, .028, paja=.52), lejos=mat_lejano())
    mu = Muros(); pf = altar(mu, mats, corte); recinto(mu, mats); cancha(mu, mats); mu.objeto(mat_piedra()); terreno(mats, lejano); arboles(arbolado)
    def zona(rg):
        if rg.random() < .55: r = math.sqrt(rg.uniform(.3, R_ALTAR ** 2)); a = rg.uniform(0, 2 * math.pi); q = (r * math.cos(a), r * math.sin(a), superficie(r) - .01); return q if not (corte and r < R_SUP + .1 and CORTE @ np.array(q[:2]) < 0) else (r * math.cos(a), abs(r * math.sin(a)), superficie(r) - .01)
        r = math.sqrt(rg.uniform(R_ALTAR ** 2 + 4, R_PATIO ** 2)); a = rg.uniform(0, 2 * math.pi); return (r * math.cos(a), r * math.sin(a), .0)
    if pasto:
        matas(zona, pasto)
        matas(lambda rg: rad(AZ[3], rg.uniform(P_R0 + 1.4, P_R1 - 1.4), rg.uniform(-6.6, 6.6), P_ALTO - .01), 2600, 10, (.06, .16))      # plataforma 4, primer plano de la foto de La Iguana
    return mats, pf


def tarde(az=238, al=40): return cielo((al, az), fuerza=.92, energia=7.6, color_sol=(1, .88, .70), angulo=.8, giro=40)
