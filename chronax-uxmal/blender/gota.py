"""Gota de lluvia sobre piedra caliza labrada. 1 unidad = 1 cm. Cámara lenta.

La gota conserva su volumen: el alto del casquete se calcula a partir del radio de contacto en cada cuadro.
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comun import *
from scipy.ndimage import gaussian_filter, map_coordinates

R0 = .34; VOL = 4 / 3 * math.pi * R0 ** 3; TC = .55; INC = math.radians(38); N_ = 110
M = Matrix.Rotation(INC, 4, "X")                           # plano inclinado: v (=-y local) baja hacia la cámara
NX, NY, W, H = 300, 460, 16.0, 24.0


def relieve_piedra():
    r = np.random.default_rng(6); f = lambda s: (lambda a: a / a.std())(gaussian_filter(r.normal(size=(NY, NX)), s, mode="wrap")); z = .055 * f(26) + .022 * f(7) + .009 * f(2.2); z -= .05 * np.clip(f(3.2) - 2.1, 0, 2)
    x = np.linspace(-W / 2, W / 2, NX); y = np.linspace(H * .72, -H * .28, NY); X, Y = np.meshgrid(x, y)
    sm = lambda d, k=.07: 1 / (1 + np.exp(-d / k)); A = np.abs(X)                                                # bloques en resalte a ambos lados, como una greca
    alza = sm(A - 1.75) * (1 - sm(A - 3.0) * sm(3.5 - A)) * (1 - sm(Y - 1.2) * sm(1.75 - Y)) * (1 - sm(Y - 8.6) * sm(9.2 - Y)) * (1 - sm(-3.1 - Y) * sm(Y + 3.7))
    z += .62 * alza + .022 * f(4.5) * alza
    z -= .016 * (X - cauce(Y)) ** 2 * 0 + .09 * np.exp(-((X - cauce(Y)) / .55) ** 2)                                 # cauce somero por donde baja la gota
    z -= np.clip((-Y - 5.6) / .5, 0, 1) ** 2 * .7
    return X, Y, z


def cauce(y): return .30 * np.sin(y * .5 + .6) + .03 * np.sin(y * 1.5)


def mat_gota():
    m = bpy.data.materials.new("Gota"); m.use_nodes = True; N = Nodos(m.node_tree); gl = N.n("BsdfGlass", Color=(.97, 1, 1, 1), Roughness=0.0, IOR=1.333).outputs[0]; tr = N.n("BsdfTransparent", Color=(.80, .88, .90, 1)).outputs[0]
    lp = N.n("LightPath"); N.pon(m.node_tree.nodes["Material Output"].inputs["Surface"], N.n("MixShader", _0=N.mate("MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"]), _1=gl, _2=tr).outputs[0]); return m


class Gota:
    NR, NA = 22, 56

    def __init__(self, mat, alto):
        self.alto = alto; C = [(i*self.NA+j, i*self.NA+(j+1) % self.NA, (i+1)*self.NA+(j+1) % self.NA, (i+1)*self.NA+j) for i in range(self.NR-1) for j in range(self.NA)]
        self.o = malla("Gota", np.random.rand(self.NR * self.NA, 3), C, mat, suave=True); self.o.matrix_world = M

    def casquete(self, x, y, a, e=0.0, vol=VOL, anillo=0.0, temblor=0.0):
        """a: radio de contacto; e: alargamiento ladera arriba; el alto sale del volumen."""
        r = np.sin(np.linspace(0, np.pi / 2, self.NR)) ; th = np.linspace(0, 2 * np.pi, self.NA, endpoint=False); Rr, T = np.meshgrid(r, th, indexing="ij"); p = .52; cola = (.5 + .5 * np.sin(T)) ** 1.6
        k = 1 + e * cola ** 2.2; ar = math.pi * a * a * (1 + e * .5) ; hh = vol * (p + 1) / ar; u = Rr * np.cos(T) * a * (1 - .22 * min(e, 1.4) * cola) * (1 + temblor * np.cos(2 * T)); v = Rr * np.sin(T) * a * k
        h = hh * (1 - Rr ** 2) ** p * (1 + anillo * (Rr ** 2 - .55) * 1.6) * (1 - .55 * min(e, 1) * cola * Rr); z = self.suelo(x + u, y + v) + np.maximum(h, 0) - .004; self.pon(np.stack([x + u, y + v, z], -1))

    def esfera(self, x, y, h, achata=1.0, R=R0):
        ph = np.linspace(0, np.pi, self.NR); th = np.linspace(0, 2 * np.pi, self.NA, endpoint=False); P_, T = np.meshgrid(ph, th, indexing="ij"); s = achata ** -.5; L = np.stack([R * s * np.sin(P_) * np.cos(T), R * s * np.sin(P_) * np.sin(T), R * achata * np.cos(P_)], -1).reshape(-1, 3)
        Mi = np.array(M.inverted())[:3, :3]; c = np.array([x, y, float(self.suelo(np.array(x), np.array(y)))]); self.pon((L + (0, 0, h)) @ Mi.T + c)

    def suelo(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); q = [np.clip((H * .72 - y) / H, 0, 1).ravel() * (NY - 1), (x / W + .5).ravel() * (NX - 1)]
        return map_coordinates(self.alto, q, order=1, mode="nearest").reshape(x.shape)

    def pon(self, V): self.o.hide_render = False; self.o.data.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); self.o.data.update()


def fase(t, tc, R=R0):
    """Radio de contacto y anillo del borde tras el impacto: expansión, retroceso y oscilación amortiguada."""
    q = t - tc; eq = R * 1.34; a = eq * (1 + 1.05 * math.exp(-q / .17) * math.sin(min(q / .075, 1) * math.pi / 2) * math.cos(q * 15 if q < 2 else 0) * 1.0); return max(a * min(1, .35 + q / .05), .1), 1.5 * math.exp(-q / .13), .05 * math.exp(-q / .35) * math.cos(q * 31)


def toma():
    s = nueva(18); c = s.cycles; c.max_bounces, c.transmission_bounces, c.glossy_bounces, c.transparent_max_bounces = 10, 8, 4, 8; c.adaptive_threshold = .03; c.use_fast_gi = False; c.diffuse_bounces = 2
    X, Y, z = relieve_piedra(); v = np.arange(NX * NY).reshape(NY, NX); q = np.stack([v[:-1, :-1], v[1:, :-1], v[1:, 1:], v[:-1, 1:]], -1).reshape(-1, 4)
    mp = material("Caliza labrada", "talla", 9.0, tinte=((.60, .54, .44), .62, 'MIX'), relieve=2.0, detalle=.75, rug=.82, bruma=False); N = Nodos(mp.node_tree); b = mp.node_tree.nodes["Principled BSDF"]; w = N.n("Attribute", dict(attribute_name="mojado")).outputs["Fac"]
    col = b.inputs["Base Color"].links[0].from_socket; N.pon(b.inputs["Base Color"], N.mezcla(w, col, N.mezcla(1.0, col, (.42, .38, .34, 1), "MULTIPLY"))); N.pon(b.inputs["Roughness"], N.mate("SUBTRACT", .82, N.mate("MULTIPLY", w, .62)))
    pi = malla("Piedra", np.stack([X, Y, z], -1).reshape(-1, 3), q.tolist(), mp, suave=True); pi.matrix_world = M; at = pi.data.attributes.new("mojado", "FLOAT", "POINT"); ag = mat_gota()
    # selva desenfocada al fondo
    cielo((47, 112), .95, 6.0, (1, .92, .78), 2, giro=60); r = np.random.default_rng(3); ho = [material("h%d" % i, color=c_, rug=.6, bruma=False) for i, c_ in enumerate(((.05, .10, .03), (.10, .16, .04), (.03, .06, .02)))]
    for i in range(90):
        R_ = r.uniform(5, 15); me = copa("fronda%d" % (i % 4), 1, i % 4, ho, 500) if i < 4 else bpy.data.meshes["fronda%d" % (i % 4)]; o = bpy.data.objects.new("Fronda", me); s.collection.objects.link(o); o.location = (r.uniform(-55, 55), r.uniform(50, 95), r.uniform(-34, 42)); o.scale = (R_,) * 3
    g = Gota(ag, z); r = np.random.default_rng(14); otras = [(Gota(ag, z), r.uniform(-4.6, 4.6), r.uniform(-4.2, 9), r.uniform(.2, 3.3), r.uniform(.16, .27)) for _ in range(13)]; otras = [(o, x if abs(x) > 1.1 else x + 1.9 * np.sign(x), y, t0, R) for o, x, y, t0, R in otras]
    per = [(Gota(ag, z), r.uniform(0, 6.283), r.uniform(1.0, 2.6), r.uniform(1.6, 4.2), r.uniform(.035, .085)) for _ in range(20)]; y0 = 4.2; x0 = float(cauce(y0)); cam = camara(50); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .30; cam.data.dof.aperture_blades = 7
    av = lambda t: float(np.interp(t, *zip(*[(0, 0), (TC + .62, 0), (TC + 1.0, .30), (TC + 1.5, 1.6), (TC + 2.0, 4.1), (TC + 2.45, 7.4), (TC + 2.9, 11.6)]))); es = [av(k / 120) for k in range(600)]; es = gaussian_filter(np.array(es), 9); av = lambda t: float(np.interp(t * 120, np.arange(600), es))
    pos = lambda t: (lambda y: np.array(M @ Vector((float(cauce(y)), y, float(g.suelo(float(cauce(y)), y)) + .15))))(y0 - av(t))
    def cuadro(i, t):
        mo = np.zeros_like(X)
        def moja(x, y, a, k=1.0): mo[:] = np.maximum(mo, k * np.clip(1.25 - np.hypot(X - x, Y - y) / (a * 1.15), 0, .5) * 2)
        if t < TC: h = R0 + (TC - t) * 15.0; g.esfera(x0, y0, h, .95 + .05 * math.sin(t * 40))
        else:
            d = av(t); y = y0 - d; vel = (av(t + .02) - av(t - .02)) / .04; a, an, te = fase(t, TC); e = min(1.5, vel * .30); g.casquete(float(cauce(y)), y, a * (1 - .10 * min(e, 1)), e, VOL * (1 - .035 * d), an, te)
            for k in np.arange(0, d + .01, .12): moja(float(cauce(y0 - k)), y0 - k, R0 * 1.25 * (1 if k > .2 else 1.0))
            moja(x0, y0, R0 * 1.9 * min(1, (t - TC) / .08))
        for o, x, y, t0, R in otras:
            if t < t0: o.esfera(x, y, R + (t0 - t) * 15.0, .95, R)
            else: a, an, te = fase(t, t0, R); o.casquete(x, y, a, .12, 4 / 3 * math.pi * R ** 3, an, te); moja(x, y, R * 2.0 * min(1, (t - t0) / .08))
        for o, an_, vh, vz, R in per:                     # salpicaduras balísticas
            q = t - TC; tv = 2 * vz / 9.0
            if q <= .02: o.o.hide_render = True; continue
            x, y = x0 + math.cos(an_) * (.35 + vh * min(q, tv)), y0 + math.sin(an_) * (.35 + vh * min(q, tv))
            if q < tv: o.esfera(x, y, R + vz * q - 4.5 * q * q, 1.0, R)
            else: o.casquete(x, y, R * 1.35, .05, 4 / 3 * math.pi * R ** 3)
        at.data.foreach_set("value", np.clip(mo, 0, 1).astype(np.float32).ravel()); pi.data.update()
        P0 = pos(t); k = suave5((t - .2) / 2.9); C = P0 + np.array([mix(-2.6, -1.0, k), mix(-8.4, -7.2, k), mix(.9, .2, k)]); mira(cam, C, P0 + np.array([0, .15, mix(.35, -.05, k)])); cam.data.dof.focus_distance = float(np.linalg.norm(C - P0)) - .15
    return "gota", N_, cuadro, None


if __name__ == "__main__":
    a = argumentos(); nombre, n, cuadro, marcas = toma()
    if a.guardar: cuadro(60, 2.0); guarda("gota_caliza")
    else: rinde(nombre, n, cuadro, a, marcas)
