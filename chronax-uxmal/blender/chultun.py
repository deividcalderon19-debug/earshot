"""Chultún: captación, boca, cuello, cámara y llenado, en corte norte-sur visto desde el sur.

Tomas: a (lluvia y entrada del agua), b (excavación y estuco), c (llenado hasta 35 m³), f (cierre, cisterna llena).
Secuencia constructiva y partes según la sección de HJPD (Chultun.jpg, CC BY 3.0); el entorno doméstico es hipotético.
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comun import *
import perfil as P

CACHE = RENDER / "cache"
CAN = 8
RP = 4.75                                                   # radio de la plataforma


def suelo(x, y):
    r = np.hypot(x, y); a = np.arctan2(y, x); z = .05 * np.clip(r - .55, 0, None)
    d = np.abs((a / (2 * np.pi / CAN) + .5) % 1 - .5) * (2 * np.pi / CAN) * r
    return z - .035 * np.exp(-(d / .075) ** 2) * np.clip((r - .2) / .3, 0, 1) * np.clip((3.2 - r) / 2.2, 0, 1)


def polar(nombre, r0, r1, nr, a0, a1, na, fz, mat, pot=1.0):
    r = r0 + (r1 - r0) * np.linspace(0, 1, nr) ** pot; a = np.linspace(a0, a1, na); Rr, A = np.meshgrid(r, a, indexing="ij"); x, y = Rr * np.cos(A), Rr * np.sin(A)
    V = np.c_[x.ravel(), y.ravel(), fz(x, y).ravel()]; C = [(i*na+j, (i+1)*na+j, (i+1)*na+j+1, i*na+j+1) for i in range(nr-1) for j in range(na-1)]
    return malla(nombre, V, C, mat, suave=True)


def terreno(x, y):
    r = np.hypot(x, y); return .10 + .05 * np.sin(x * .7 + 1) * np.cos(y * .9) * np.clip((r - RP) / 3, 0, 1) - .0006 * np.clip(r - 12, 0, 60) ** 2 * 0


class Reloj:
    """Valores que cambian por cuadro dentro de los materiales."""
    def __init__(self, **v): self.v = dict(v); self.n = {k: [] for k in v}

    def nodo(self, N, k): x = N.t.nodes.new("ShaderNodeValue"); x.outputs[0].default_value = self.v[k]; self.n[k].append(x); return x.outputs[0]

    def pon(self, **v):
        if "yc" in v: v["yr"] = -.003 if v["yc"] > -.72 else -60.0
        for k, w in v.items():
            self.v[k] = w
            for x in self.n[k]: x.outputs[0].default_value = float(w)


def escena(final=False):
    s = nueva(12); s.cycles.transparent_max_bounces = 12; Rj = Reloj(yc=-60.0, yr=-60.0, tapon=1.0, estuco=-9.0, nivel=-9.0, t=0.0, flujo=0.0, brillo=0.0)
    corta = lambda N, g: N.mate("LESS_THAN", N.n("SeparateXYZ", Vector=g.outputs["Position"]).outputs[1], Rj.nodo(N, "yc"))
    corta2 = lambda N, g: N.mate("LESS_THAN", N.n("SeparateXYZ", Vector=g.outputs["Position"]).outputs[1], Rj.nodo(N, "yr"))
    bajo = lambda k: (lambda N, g: N.mate("LESS_THAN", N.mate("ADD", N.n("SeparateXYZ", Vector=g.outputs["Position"]).outputs[2], N.mate("MULTIPLY", N.n("TexNoise", Scale=2.6, Detail=3.0).outputs[0], .5)), N.mate("ADD", Rj.nodo(N, k), .25)))
    encima = lambda k: (lambda N, g: N.mate("GREATER_THAN", N.mate("ADD", N.n("SeparateXYZ", Vector=g.outputs["Position"]).outputs[2], N.mate("MULTIPLY", N.n("TexNoise", Scale=2.6, Detail=3.0).outputs[0], .5)), N.mate("ADD", Rj.nodo(N, k), .25)))
    kw = dict(bruma=False)
    M = dict(roca=material("Roca caliza", "estrato", 4.4, relieve=1.7, detalle=.35, tinte=((.93, .89, .80), .7), **kw), tierra=material("Kankab", "tierra", 1.6, relieve=1.4, **kw), relleno=material("Relleno", "piramide", 2.1, tinte=((.84, .78, .70), .8), relieve=1.6, **kw),
             plat=material("Plataforma estucada", "estuco", 5.2, tinte=((.50, .475, .42), .9), rug=.34, detalle=.6, recorte=corta, **kw), canto=material("Estuco en corte", "estuco", 2.4, tinte=((.98, .94, .86), .6), **kw),
             hierba=material("Hierba", "hierba", 5.5, tinte=((.80, .86, .58), .7), detalle=.8, relieve=1.6, recorte=corta), anillo=material("Anillo", "talla", 1.3, tinte=((.84, .80, .72), .7), relieve=1.5, detalle=.6, rug=.5, recorte=corta2, **kw),
             cuello=material("Mampostería del cuello", "talla", 1.1, tinte=((.90, .84, .74), .8), relieve=1.6, **kw), camara=material("Cámara excavada", "roca", 2.6, tinte=((.80, .70, .56), .85), relieve=2.6, detalle=.6, **kw), tapon=material("Roca sin excavar", "estrato", 4.4, relieve=1.7, detalle=.35, tinte=((.93, .89, .80), .7), recorte=encima("tapon"), **kw))
    # estuco interior: aparece de arriba abajo, con cáusticas por debajo del agua
    me = material("Estuco interior", "estuco", 2.2, tinte=((.97, .93, .85), .6), relieve=.8, detalle=.4, rug=.55, recorte=bajo("estuco"), **kw); N = Nodos(me.node_tree); b = me.node_tree.nodes["Principled BSDF"]; g = N.n("NewGeometry").outputs["Position"]; z = N.n("SeparateXYZ", Vector=g).outputs[2]
    nz = N.n("TexNoise", dict(noise_dimensions="4D"), Vector=g, W=Rj.nodo(N, "t"), Scale=3.4, Detail=1.2, Distortion=.6).outputs[0]; fil = N.mate("POWER", N.mate("SUBTRACT", 1.0, N.mate("MULTIPLY", N.mate("ABSOLUTE", N.mate("SUBTRACT", nz, .5)), 7.0), limita=True), 3.0)
    dentro = N.mate("LESS_THAN", z, Rj.nodo(N, "nivel")); b.inputs["Emission Color"].default_value = (.55, .95, .92, 1)
    N.pon(b.inputs["Emission Strength"], N.mate("ADD", N.mate("MULTIPLY", N.mate("MULTIPLY", fil, dentro), .20), Rj.nodo(N, "brillo"))); M["estuco"] = me
    M["banda"] = material("Banda de estuco", "estuco", 1.6, tinte=((1, .97, .90), .5), recorte=bajo("estuco"), **kw)
    # --- corte
    zz = np.r_[np.linspace(0, P.Z_CUELLO, 10), np.linspace(P.Z_CUELLO, P.FONDO + .42, 60)[1:], P.FONDO + .42 * (1 - np.sin(np.linspace(0, np.pi / 2, 14)))[1:]]; zz[-1] = P.FONDO + 1e-4; rr = P.radio(zz)
    dr, dz = np.gradient(rr), np.gradient(zz); ln = np.hypot(dr, dz); roc, zo = rr - dz / ln * P.ENLUCIDO, zz + dr / ln * P.ENLUCIDO; zo[0] = 0; roc[-1] = rr[-1]; zo[-1] = P.FONDO - P.ENLUCIDO          # cara exterior del enlucido
    xs = np.linspace(P.CUELLO + P.ENLUCIDO, RP, 90); zt = suelo(xs, 0 * xs)
    for sg in (-1, 1):
        perf = [(sg * a, c) for a, c in zip(roc, zo)] + [(0, P.FONDO - P.ENLUCIDO)]
        poli = perf + [(0, -16), (sg * 40, -16), (sg * 40, .1), (sg * RP, .1)] + [(sg * a, c - .02) for a, c in zip(xs[::-1], zt[::-1])]
        V = [(x, 0, zc) for x, zc in poli]; malla("Corte " + "ew"[sg < 0], V, [tuple(range(len(V)))], M["roca"])
        rg = np.random.default_rng(5 + sg); xh = np.linspace(RP - .05, 40, 120); pf = .42 + .16 * np.interp(xh, np.linspace(0, 40, 90), gaus(rg, 90)); V = [(sg * x, -.006, terreno(x, 0)) for x in xh] + [(sg * x, -.006, .1 - p) for x, p in zip(xh[::-1], pf[::-1])]
        malla("Suelo en corte", V, [(i, i + 1, 238 - i, 239 - i) for i in range(119)], M["tierra"])
        xr = np.linspace(P.CUELLO + .22, RP, 90); pr = .30 + .05 * gaus(rg, 90); V = [(sg * x, -.008, suelo(x, 0) - .01) for x in xr] + [(sg * x, -.008, suelo(x, 0) - p) for x, p in zip(xr[::-1], pr[::-1])]
        malla("Relleno en corte", V, [(i, i + 1, 178 - i, 179 - i) for i in range(89)], M["relleno"]); V = [(sg * x, -.012, suelo(x, 0) + .002) for x in xr] + [(sg * x, -.012, suelo(x, 0) - .055) for x in xr[::-1]]
        malla("Firme de estuco", V, [(i, i + 1, 178 - i, 179 - i) for i in range(89)], M["canto"])
        B = Bloques(); e = np.linspace(-.06, -1.05, 6)
        for i in range(5): B.caja(*sorted((sg * (P.CUELLO + P.ENLUCIDO), sg * (P.CUELLO + P.ENLUCIDO + [.20, .27, .18, .25, .21][i]))), -.014, .10, e[i + 1] + .008, e[i] - .008, .012)
        B.objeto("Mampostería del cuello", M["cuello"])
        k = len(zz); V = [(sg * a, -.016, c) for a, c in zip(rr, zz)] + [(sg * a, -.016, c) for a, c in zip(roc, zo)]; malla("Banda", V, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], M["banda"])
    V = [(-rr[-1], -.016, P.FONDO), (rr[-1], -.016, P.FONDO), (rr[-1], -.016, P.FONDO - .05), (-rr[-1], -.016, P.FONDO - .05)]; malla("Banda fondo", V, [(0, 1, 2, 3)], M["banda"])
    # --- cámara (mitad posterior)
    na = 72; a = np.linspace(0, np.pi, na); rg = np.random.default_rng(9); ru = np.stack([np.interp(a, np.linspace(0, np.pi, 26), gaus(rg, 26)) for _ in zz]); from_z = np.array([gaus(rg, len(zz), 5) for _ in range(na)]).T
    def casco(nombre, rad, rug, mat, dz=0.0):
        V = [(r_ * np.cos(t), r_ * np.sin(t), zc - dz * (zc / P.FONDO) ** 6) for i, (r, zc) in enumerate(zip(rad, zz)) for j, t in enumerate(a) for r_ in [r + rug * abs(ru[i, j] + from_z[i, j]) * math.sin(t) * min(1, r)]]
        C = [(i*na+j, i*na+j+1, (i+1)*na+j+1, (i+1)*na+j) for i in range(len(zz)-1) for j in range(na-1)] + [tuple((len(zz)-1)*na+j for j in range(na))]
        return malla(nombre, V, C, mat, suave=True)
    casco("Cámara excavada", roc + .012, .05, M["camara"], .045); casco("Estuco interior", rr, .004, M["estuco"])
    zq = zo; V = [(a_, .002, c) for a_, c in zip(roc, zq)] + [(-a_, .002, c) for a_, c in zip(roc[::-1], zq[::-1])]; tap = malla("Roca sin excavar", V, [tuple(range(len(V)))], M["tapon"])
    # mitad frontal del cuello y sombra interior, solo mientras el terreno está completo
    a2 = np.linspace(np.pi, 2 * np.pi, 40); V = [(P.CUELLO * math.cos(t), P.CUELLO * math.sin(t), zc) for zc in (.13, -1.2) for t in a2]; malla("Cuello frontal", V, [(j, j + 1, j + 41, j + 40) for j in range(39)], M["anillo"], suave=True)
    V = [(.5 * math.cos(t), .5 * math.sin(t), -.62) for t in np.linspace(0, 2 * np.pi, 32, endpoint=False)]; fondo_osc = malla("Sombra interior", V, [tuple(range(32))], material("Oscuro", color=(.006, .008, .008), bruma=False))
    # --- superficie
    for a0, a1 in ((0, np.pi), (np.pi, 2 * np.pi)):
        polar("Plataforma", P.CUELLO, RP, 70, a0, a1, 200, suelo, M["plat"]); polar("Terreno", RP - .02, 70, 60, a0, a1, 120, terreno, M["hierba"], 2.0)
    B, rg = Bloques(), np.random.default_rng(2); n = 46
    for i in range(n):                                       # bordillo de la plataforma
        t = (i + .5) / n * 2 * np.pi; B.caja(-.13, .13, -.30, .30, -.15, .09 + rg.uniform(0, .03), .025, Matrix.Translation((RP * math.cos(t), RP * math.sin(t), .17)) @ Matrix.Rotation(t, 4, "Z"))
    for i in range(CAN):                                     # anillo: ocho piedras con canales entre ellas y losa anular encima
        t0 = (i + .5) * 2 * np.pi / CAN; h = 2 * np.pi / CAN / 2 - .17; arco = np.linspace(t0 - h, t0 + h, 6); po = [(r, t) for r, ts in ((.33, arco), (.62, arco[::-1])) for t in ts]
        V = [(r * math.cos(t), r * math.sin(t), q) for q in (-.04, .125) for r, t in po]; m_ = len(po); B.agrega(V, [tuple(range(m_ - 1, -1, -1)), tuple(range(m_, 2 * m_))] + [(j, (j+1) % m_, (j+1) % m_ + m_, j + m_) for j in range(m_)])
    for a0 in (0, np.pi):
        arco = np.linspace(a0, a0 + np.pi, 25); po = [(r, t) for r, ts in ((.27, arco), (.66, arco[::-1])) for t in ts]; m_ = len(po)
        V = [(r * math.cos(t), r * math.sin(t), q) for q in (.13, .235) for r, t in po]; B.agrega(V, [tuple(range(m_ - 1, -1, -1)), tuple(range(m_, 2 * m_))] + [(j, (j+1) % m_, (j+1) % m_ + m_, j + m_) for j in range(m_)])
    B.objeto("Anillo y bordillo", M["anillo"])
    casa(M); rg = np.random.default_rng(31); q = []
    while len(q) < 360:
        x, y = rg.uniform(-46, 46), rg.uniform(5.5, 60)
        if y > 13 + .1 * abs(x) or (abs(x) > 8.5 and y > 6): q.append((x, y))
    selva(np.array(q), np.full(len(q), .0), 6, (1.7, 3.6), 2600)
    q = [(rg.uniform(5.3, 9.5) * k, rg.uniform(1.0, 8)) for k in (-1, 1) for _ in range(16)]; selva(np.array(q), np.full(len(q), -.1), 7, (.22, .62), 900)
    # --- luz: cielo cubierto, clave suave y resplandor interior
    cielo((48, 212), 1.35, 2.3, (1, .95, .86), 9, giro=120, tinte=((.60, .68, .70), .62))
    L = bpy.data.lights.new("Interior", "AREA"); L.energy = 85; L.size = 2.6; L.color = (1, .90, .74); o = bpy.data.objects.new("Interior", L); s.collection.objects.link(o); o.location = (-1.1, -3.6, -2.2); o.rotation_euler = (math.radians(96), 0, math.radians(-16)); o.visible_glossy = False
    L = bpy.data.lights.new("Boca", "SPOT"); L.energy = 260; L.spot_size = math.radians(34); L.spot_blend = .7; L.shadow_soft_size = .12; L.color = (.86, .95, 1); o = bpy.data.objects.new("Boca", L); s.collection.objects.link(o); o.location = (0, .12, .9)
    return s, Rj, tap, corta, fondo_osc, o


def gaus(rg, n, s=2.2):
    from scipy.ndimage import gaussian_filter1d
    v = gaussian_filter1d(rg.normal(size=n + 20), s)[10:-10]; return v / (v.std() + 1e-9)


def casa(M):
    """Casa maya de planta absidal (na) con techo de palma, al fondo."""
    w = material("Muro de bajareque", "estuco", 3, tinte=((.86, .76, .62), .9), relieve=2.0, bruma=False); t = material("Palma", "palma", 1, uv=True, escala_uv=1.5, relieve=2.2, tinte=((.86, .80, .68), .6), bruma=False); ne = material("Vano casa", color=(.015, .012, .01), bruma=False)
    for (cx, cy, g, k) in ((-3.1, 11.5, .12, 1.0), (6.9, 15.5, -.35, .95)):
        Mz = Matrix.Translation((cx, cy, .05)) @ Matrix.Rotation(g, 4, "Z") @ Matrix.Scale(k, 4); u = np.linspace(0, 2 * np.pi, 60, endpoint=False); f = lambda a, b, c: (np.sign(np.cos(u)) * b + a * np.cos(u), a * c * np.sin(u))
        def anillos(niveles): return np.concatenate([np.c_[f(a, b, c)[0], f(a, b, c)[1], np.full(60, z)] for a, b, c, z in niveles])
        def casq(nm, niv, mat, esc):
            V = anillos(niv); V = (np.c_[V, np.ones(len(V))] @ np.array(Mz).T)[:, :3]; m = len(niv); o = malla(nm, V, [(i*60+j, i*60+(j+1) % 60, (i+1)*60+(j+1) % 60, (i+1)*60+j) for i in range(m-1) for j in range(60)], mat, suave=True); ul = o.data.uv_layers.new(name="UV")
            for p in o.data.polygons:
                i, j = divmod(p.index, 60)
                for l, (a_, b_) in zip(p.loop_indices, ((j, i), (j+1, i), (j+1, i+1), (j, i+1))): ul.data[l].uv = (a_ / 60 * 12 / esc, b_ * 1.1 / esc)
        casq("Muro casa", [(1.9, 1.5, 1, 0), (1.9, 1.5, 1, 2.1)], w, 1.5); casq("Techo casa", [(2.55, 1.55, 1, 1.75), (2.0, 1.45, 1, 2.6), (1.2, 1.35, 1, 3.7), (.45, 1.3, .8, 4.65), (.12, 1.28, .8, 4.85)], t, 1.5)
        B = Bloques(); B.caja(-.45, .45, -1.95, -1.7, 0, 1.85, M=Mz); B.objeto("Puerta casa", ne)


def mat_agua(nombre, tinte=(.62, .88, .88), lechoso=.16, corte=None, charco=None):
    """Agua sin refracción de trayecto: transparencia teñida, reflejo de Fresnel y una fracción difusa por aire atrapado."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N = Nodos(m.node_tree); sal = m.node_tree.nodes["Material Output"]
    tr = N.n("BsdfTransparent", Color=(*tinte, 1)).outputs[0]; gl = N.n("BsdfAnisotropic", Color=(1, 1, 1, 1), Roughness=.06).outputs[0]; di = N.n("BsdfDiffuse", Color=(.80, .93, .94, 1)).outputs[0]
    if charco: lechoso = N.mate("ADD", charco, N.mate("MULTIPLY", N.mate("GREATER_THAN", N.n("SeparateXYZ", Vector=N.n("NewGeometry").outputs["Position"]).outputs[2], P.FONDO + .36), lechoso - charco))
    lw = N.n("LayerWeight", Blend=.34); x = N.n("MixShader", _0=lechoso, _1=tr, _2=di).outputs[0]; x = N.n("MixShader", _0=N.mate("MULTIPLY", lw.outputs[0], 1.15, limita=True), _1=x, _2=gl).outputs[0]
    if corte: x = N.n("MixShader", _0=corte(N, N.n("NewGeometry")), _1=x, _2=N.n("BsdfTransparent").outputs[0]).outputs[0]
    N.pon(sal.inputs["Surface"], x); return m


class Escorrentia:
    def __init__(self, corta, Rj):
        d = np.load(CACHE / "escorrentia.npz"); self.h, self.s, L = d["h"], d["veta"], float(d["L"]); n = self.h.shape[1]; e = (np.arange(n) + .5) * 2 * L / n - L; X, Y = np.meshgrid(e, e, indexing="ij"); self.z0 = suelo(X, Y); r = np.hypot(X, Y); self.den = (r < RP - .2)
        v = np.arange(n * n).reshape(n, n); q = np.stack([v[:-1, :-1], v[1:, :-1], v[1:, 1:], v[:-1, 1:]], -1).reshape(-1, 4); rc = r.ravel()[q].mean(1); q = q[(rc < RP - .15) & (rc > .30)]; self.co = np.stack([X, Y, self.z0], -1).reshape(-1, 3).astype(np.float32)
        m = bpy.data.materials.new("Escorrentía"); m.use_nodes = True; N = Nodos(m.node_tree); h = N.n("Attribute", dict(attribute_name="h")).outputs["Fac"]; w = N.n("Attribute", dict(attribute_name="veta")).outputs["Fac"]
        f = N.mate("MULTIPLY", h, 1.0, limita=True); po = N.n("SeparateXYZ", Vector=N.n("NewGeometry").outputs["Position"]); rr_ = N.mate("SQRT", N.mate("ADD", N.mate("MULTIPLY", po.outputs[0], po.outputs[0]), N.mate("MULTIPLY", po.outputs[1], po.outputs[1]))); an = N.mate("ARCTAN2", po.outputs[1], po.outputs[0]); tt = Rj.nodo(N, "flujo")
        # rizos que avanzan hacia la boca: se aceleran conforme convergen
        ra = N.mate("POWER", rr_, 1.5); ve = lambda ka, kr, v_, z_: N.n("CombineXYZ", X=N.mate("MULTIPLY", an, ka), Y=N.mate("ADD", N.mate("MULTIPLY", ra, kr), N.mate("MULTIPLY", tt, v_)), Z=z_).outputs[0]
        n1 = N.n("TexNoise", Vector=ve(9.0, 1.15, 1.5, 0.0), Scale=1.0, Detail=3.0, Roughness=.62).outputs[0]; n2 = N.n("TexNoise", Vector=ve(26.0, 2.6, 3.2, 4.0), Scale=1.0, Detail=2.0).outputs[0]
        ri = N.mate("ADD", N.mate("MULTIPLY", n1, .6), N.mate("MULTIPLY", n2, .4)); bu = N.n("Bump", Strength=.85, Distance=.035, Height=ri).outputs[0]; hilo = N.mate("POWER", N.mate("MULTIPLY", N.mate("SUBTRACT", ri, .44), 4.2, limita=True), 1.6)
        gl = N.n("BsdfAnisotropic", Color=(.92, .98, 1, 1), Roughness=.07, Normal=bu).outputs[0]; di = N.n("BsdfDiffuse", Color=(.66, .88, .90, 1)).outputs[0]; tr = N.n("BsdfTransparent", Color=(.72, .86, .86, 1)).outputs[0]; lw = N.n("LayerWeight", Blend=.45, Normal=bu).outputs[0]
        x = N.n("MixShader", _0=N.mate("MULTIPLY", N.mate("MULTIPLY", hilo, N.mate("ADD", N.mate("MULTIPLY", w, .9), .15)), 1.0, limita=True), _1=tr, _2=di).outputs[0]; x = N.n("MixShader", _0=N.mate("ADD", N.mate("MULTIPLY", lw, .8), .05, limita=True), _1=x, _2=gl).outputs[0]
        x = N.n("MixShader", _0=f, _1=N.n("BsdfTransparent").outputs[0], _2=x).outputs[0]; x = N.n("MixShader", _0=corta(N, N.n("NewGeometry")), _1=x, _2=N.n("BsdfTransparent").outputs[0]).outputs[0]; N.pon(m.node_tree.nodes["Material Output"].inputs["Surface"], x)
        me = bpy.data.meshes.new("Escorrentía"); me.from_pydata(self.co.tolist(), [], q.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(q)); me.materials.append(m); self.a = me.attributes.new("h", "FLOAT", "POINT"); self.b = me.attributes.new("veta", "FLOAT", "POINT"); self.o = bpy.data.objects.new("Escorrentía", me); self.o.visible_shadow = False; bpy.context.scene.collection.objects.link(self.o)

        self.coronas()

    def coronas(self, n=170, k=14):
        r = np.random.default_rng(12); self.cn, self.ck = n, k; self.fase = r.random(n); self.rg = r.integers(0, 1 << 30, n); a = np.linspace(0, 2 * np.pi, k, endpoint=False); self.cu = np.c_[np.cos(a), np.sin(a)]
        m = bpy.data.materials.new("Corona"); m.use_nodes = True; N = Nodos(m.node_tree); N.pon(m.node_tree.nodes["Material Output"].inputs["Surface"], N.n("MixShader", _0=.5, _1=N.n("BsdfTransparent").outputs[0], _2=N.n("BsdfDiffuse", Color=(.9, .97, .98, 1)).outputs[0]).outputs[0])
        C = [(c * 2 * k + j, c * 2 * k + (j + 1) % k, c * 2 * k + (j + 1) % k + k, c * 2 * k + j + k) for c in range(n) for j in range(k)]; self.oc = malla("Coronas", np.random.rand(2 * k * n, 3), C, m); self.oc.visible_shadow = False

    def pon_coronas(self, t, ymin):
        e = t / .30 + self.fase; c, e = np.floor(e).astype(int), e % 1; V = []
        for i in range(self.cn):
            r = np.random.default_rng(int(self.rg[i]) + int(c[i])); R_, a = 4.5 * math.sqrt(r.uniform(.03, 1)), r.uniform(0, 6.283); x, y = R_ * math.cos(a), R_ * math.sin(a); q = (.012 + .055 * e[i]) * (1 if y > ymin else 0); z = float(suelo(x, y)) + .016; g = .0055 * (1 - e[i])
            V.append(np.c_[x + self.cu * (q, q), np.full(self.ck, z + .03 * math.sin(math.pi * e[i]) * (1 - e[i]))]); V.append(np.c_[x + self.cu[:, :1] * (q + g), y + self.cu[:, 1:] * (q + g), np.full(self.ck, z)]); V[-2][:, 1] += y - x
        self.oc.data.vertices.foreach_set("co", np.concatenate(V).ravel()); self.oc.data.update()

    def pon(self, i):
        i = min(max(i, 0), len(self.h) - 1); h, s = self.h[i].astype(np.float32), self.s[i].astype(np.float32); self.co[:, 2] = (self.z0 + .007 + np.clip(h, 0, .03) * 1.1 + .006 * (s - .5) * np.clip(h / .002, 0, 1)).ravel(); me = self.o.data; me.vertices.foreach_set("co", self.co.ravel())
        self.o.data.attributes["h"].data.foreach_set("value", np.clip((h - .0003) / .0016, 0, 1).ravel()); self.o.data.attributes["veta"].data.foreach_set("value", s.ravel()); me.update()


class Chorro:
    """Malla del líquido simulado; recorta lo que queda por debajo del nivel cuando la cisterna se llena."""
    def __init__(self): self.m = mat_agua("Agua del chorro", (.46, .82, .84), .34, charco=.07); self.o = None

    def pon(self, i, sobre=None):
        i = None if i is None else i - i % 2
        if self.o: me = self.o.data; bpy.data.objects.remove(self.o); bpy.data.meshes.remove(me); self.o = None
        if i is None or not (CACHE / f"malla_{i:04d}.npz").exists(): return
        d = np.load(CACHE / f"malla_{i:04d}.npz"); v, t = d["v"], d["t"]
        if sobre is not None:                                  # del depósito simulado se conserva solo el chorro y su salpicadura
            q = v[t]; t = t[((q[:, :, 2] > sobre) & (np.hypot(q[:, :, 0], q[:, :, 1]) < .30 + .9 * np.clip(q[:, :, 2] - sobre, 0, .5))).all(1)]
        if not len(t): return
        u, inv = np.unique(t, return_inverse=True); v, t = v[u], inv.reshape(-1, 3); me = bpy.data.meshes.new("Agua"); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(len(t) * 3); me.loops.foreach_set("vertex_index", t.ravel().astype(np.int32)); me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, len(t) * 3, 3, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(t), bool)); me.update(calc_edges=True); me.materials.append(self.m)
        self.o = bpy.data.objects.new("Agua", me); self.o.visible_shadow = False; bpy.context.scene.collection.objects.link(self.o)


class Deposito:
    """Agua acumulada: superficie con ondas que nacen en el impacto y cara frontal contra el plano de corte."""
    NR, NA, NZ, NX = 44, 60, 30, 90

    def __init__(self):
        C = [(i*self.NA+j, (i+1)*self.NA+j, (i+1)*self.NA+j+1, i*self.NA+j+1) for i in range(self.NR-1) for j in range(self.NA-1)]; self.s = malla("Superficie", np.random.rand(self.NR * self.NA, 3), C, mat_agua("Superficie", (.60, .88, .88), .10), suave=True); self.s.visible_shadow = False
        m = bpy.data.materials.new("Agua en corte"); m.use_nodes = True; N = Nodos(m.node_tree); p = N.n("Attribute", dict(attribute_name="prof")).outputs["Fac"]; c = N.mezcla(p, (.62, .90, .90, 1), (.16, .50, .55, 1)); tr = N.n("BsdfTransparent", Color=c).outputs[0]; em = N.n("Emission", Color=N.mezcla(p, (.05, .30, .31, 1), (.01, .10, .125, 1)), Strength=.42).outputs[0]; x = N.n("AddShader", _0=tr, _1=em).outputs[0]
        x = N.n("MixShader", _0=.035, _1=x, _2=N.n("BsdfAnisotropic", Roughness=.08).outputs[0]).outputs[0]; N.pon(m.node_tree.nodes["Material Output"].inputs["Surface"], x)
        C = [(i*self.NX+j, i*self.NX+j+1, (i+1)*self.NX+j+1, (i+1)*self.NX+j) for i in range(self.NZ-1) for j in range(self.NX-1)]; self.f = malla("Agua en corte", np.random.rand(self.NZ * self.NX, 3), C, m); self.f.data.attributes.new("prof", "FLOAT", "POINT"); self.f.visible_shadow = False
        g = np.random.default_rng(8); self.gn = 130; self.gf = g.random(self.gn); self.ga = g.uniform(0, math.pi, self.gn); self.gh = g.uniform(.15, .95, self.gn); self.gv = g.uniform(1.2, 2.9, self.gn); self.gr = g.uniform(.006, .020, self.gn); oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); self.oc = oc
        ca = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]; self.g = malla("Salpicadura", np.random.rand(6 * self.gn, 3), [tuple(6 * i + j for j in f) for i in range(self.gn) for f in ca], mat_agua("Gotas", (.7, .92, .92), .55), suave=True); self.g.visible_shadow = False
        r = np.random.default_rng(3); self.am = r.uniform(.3, 1, 9); self.di = r.uniform(0, 6.28, 9); self.k = r.uniform(3.5, 11, 9)

    def onda(self, x, y, t, fuerza):
        d = np.hypot(x, y - .12); e = 0
        for k, f, am in ((16, 0, 1), (23, 1.3, .7), (9, 2.1, .8)): w = math.sqrt(9.81 * k); e = e + am * np.cos(k * d - w * t + f) * np.exp(-d / .75) / (1 + 2.2 * d)
        e2 = sum(a * np.cos(k * (x * math.cos(q) + y * math.sin(q)) - math.sqrt(9.81 * k) * t + q * 3) for a, q, k in zip(self.am, self.di, self.k)); return fuerza * (.030 * e + .0022 * e2)

    def pon(self, z, t, fuerza=1.0):
        ve = z > P.FONDO + .03; self.s.hide_render = self.f.hide_render = self.g.hide_render = not ve
        if not ve: return
        e = ((t / .62 + self.gf) % 1) * .62; c = np.stack([self.gh * e * np.cos(self.ga), .06 + self.gh * e * np.sin(self.ga), z + self.gv * e - 4.905 * e * e], -1); k = np.where(c[:, 2] > z, self.gr, 0) * fuerza; self.g.data.vertices.foreach_set("co", (c[:, None] + self.oc[None] * k[:, None, None]).ravel()); self.g.data.update()
        R_ = float(P.radio(z)); r = np.linspace(.001, R_ + .01, self.NR); a = np.linspace(0, np.pi, self.NA); A, B = np.meshgrid(r, a, indexing="ij"); x, y = A * np.cos(B), A * np.sin(B) + .002; self.s.data.vertices.foreach_set("co", np.stack([x, y, z + self.onda(x, y, t, fuerza)], -1).ravel()); self.s.data.update()
        u = np.linspace(0, 1, self.NZ); zz = P.FONDO + .004 + (z - P.FONDO - .004) * u; rr = P.radio(np.minimum(zz, z)); q = np.linspace(-1, 1, self.NX); X = rr[:, None] * q; Z = zz[:, None] + (u[:, None] ** 6) * self.onda(X, 0 * X, t, fuerza)
        self.f.data.vertices.foreach_set("co", np.stack([X, 0 * X + .0015, Z], -1).ravel()); self.f.data.attributes["prof"].data.foreach_set("value", np.clip((z - Z) / 3.4, 0, 1).ravel()); self.f.data.update()


PUNTOS = dict(captacion=(2.5, 0, .1), boca=(0, 0, .24), cuello=(P.CUELLO, 0, -.72), camara=(1.45, 0, -3.3), pared=(-1.9, 0, -3.3), pared_d=(1.93, 0, -3.9), fondo=(0, 0, P.FONDO))


def toma(que):
    s, Rj, tap, corta, osc, foco = escena(); cam = camara(35); esc, cho, dep = Escorrentia(corta, Rj), Chorro(), Deposito(); tap.hide_render = que != "b"; est = {}
    def marcas(i, t): return {k: proyecta(cam, v) for k, v in PUNTOS.items()} | dict(agua=proyecta(cam, (0, 0, est["z"])), nivel=est["z"], litros=round(est.get("v", 0) * 1000))
    cf = bpy.data.objects["Cuello frontal"]                 # se oculta al abrirse el corte, para que no parezca un tubo suelto
    if que == "a":                                         # t = segundos desde el inicio de la escena 3
        n = 350
        def cuadro(i, t):
            P_ = trayecto([(0, (2.9, -6.6, 5.0)), (2.6, (1.9, -4.9, 2.9)), (5.0, (.7, -2.5, 1.55)), (6.2, (.25, -3.3, .85)), (8.2, (0, -9.4, -2.75)), (11.7, (0, -9.9, -3.0))], t); Q = trayecto([(0, (-.2, .9, 0)), (2.6, (0, .5, .0)), (5.0, (0, .08, .05)), (6.2, (0, .1, -.35)), (8.2, (0, 0, -2.95)), (11.7, (0, 0, -3.15))], t); mira(cam, P_, Q)
            cf.hide_render = t > 5.55; Rj.pon(yc=trayecto([(0, -60), (5.3, -6), (6.5, -.003), (20, -.003)], t) if t > 5.3 else -60, estuco=-9, t=t * .8, flujo=t); osc.hide_render = t > 5.9; foco.hide_render = t < 5.9; esc.pon_coronas(t, 0.0 if t > 5.9 else -9); esc.pon(i); k = round((t - 3.4) * 30); z = P.FONDO + .30 + .16 * np.clip((t - 4.4) / 7.3, 0, 1); cho.pon(k if k >= 0 else None, z + .03 if t > 4.4 else None); dep.pon(z if t > 4.4 else -9, t); est["z"] = z
    elif que == "b":
        n = 208; esc.o.hide_render = esc.oc.hide_render = osc.hide_render = True; cho.pon(None); dep.pon(-9, 0)
        def cuadro(i, t):
            mira(cam, trayecto([(0, (0, -9.9, -3.0)), (2.8, (.15, -9.2, -3.15)), (5.2, (.75, -5.9, -3.5)), (6.95, (.85, -5.5, -3.55))], t), trayecto([(0, (0, 0, -3.15)), (2.8, (.1, 0, -3.3)), (5.2, (.75, 0, -3.75)), (6.95, (.85, 0, -3.8))], t))
            Rj.pon(yc=-.003, tapon=trayecto([(0, .6), (.45, .35), (2.7, P.FONDO - .5), (9, -7)], t), estuco=trayecto([(0, .6), (2.75, .5), (4.7, P.FONDO - .5), (9, -7)], t), brillo=.10 * math.exp(-((t - 4.9) / .55) ** 2)); tap.hide_render = t > 2.9; est["z"] = P.FONDO
    elif que == "c":
        n = 168
        def cuadro(i, t):
            v0 = float(P.volumen(P.FONDO + .30)); v = v0 + (P.LLENO - v0) * suave((t - .25) / 3.85); z = P.nivel(v); est.update(z=z, v=v); Rj.pon(yc=-.003, estuco=-9, nivel=z, t=t * 1.1, flujo=t); osc.hide_render = True; esc.pon_coronas(t, 0); esc.pon(i + 120); cho.pon(70 + i, z + .03); dep.pon(z, t)
            mira(cam, trayecto([(0, (.85, -5.5, -3.55)), (1.5, (.1, -9.4, -3.0)), (4.2, (0, -9.7, -2.9)), (5.6, (0, -2.6, -3.4))], t), trayecto([(0, (.85, 0, -3.8)), (1.5, (.05, 0, -3.15)), (4.2, (0, 0, -3.05)), (5.6, (0, 0, -3.5))], t))
    else:
        n = 110; z = P.nivel(P.LLENO)
        def cuadro(i, t):
            cf.hide_render = t > .15; est.update(z=z, v=P.LLENO); Rj.pon(yc=trayecto([(0, -4), (.8, -.003), (9, -.003)], t), estuco=-9, nivel=z, t=t * .7, flujo=t); osc.hide_render = True; esc.pon_coronas(t, 0 if t > .5 else -9); esc.pon(i + 200); cho.pon(110 + i, z + .03); dep.pon(z, t, .8)
            mira(cam, trayecto([(0, (.5, -3.0, 2.3)), (1.0, (.3, -4.2, .8)), (2.6, (0, -9.4, -2.75)), (3.7, (0, -9.7, -2.85))], t), trayecto([(0, (0, .3, .1)), (1.0, (0, .1, -.5)), (2.6, (0, 0, -2.9)), (3.7, (0, 0, -3.0))], t))
    return "chultun_" + que, n, cuadro, marcas


if __name__ == "__main__":
    a = argumentos(); nombre, n, cuadro, marcas = toma(a.toma)
    if a.guardar: cuadro(n - 1, (n - 1) / FPS); guarda("chultun")
    else: rinde(nombre, n, cuadro, a, marcas)
