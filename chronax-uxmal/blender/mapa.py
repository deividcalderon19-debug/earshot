"""Mapa 3D. Toma a: México y península de Yucatán. Toma b: bloque de relieve de la región Puuc con imagen Sentinel-2.

Elevación: Terrain Tiles (AWS), límites: Natural Earth, imagen: Copernicus Sentinel-2 (29 de marzo de 2024). Ver fuentes.md.
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comun import *
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_erosion, binary_dilation, zoom

D = RAIZ / "datos"; GEO = json.loads((D / "geo.json").read_text()); EX_MX, EX_PU = 14.0, 6.0


def rampa(v, xs, cs): return np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1)


def textura_mexico():
    f = TEX / "mapa_mexico.jpg"
    if f.exists(): return f
    z = np.load(D / "mexico_dem.npy").astype(np.float32); ti, mx, yu = (np.asarray(Image.open(D / n).convert("L")) > 127 for n in ("tierra.png", "mexico.png", "yucatan.png"))
    mar = rampa(gaussian_filter(z, 2), [-5000, -3000, -1200, -200, -60, 0], [(6, 18, 24), (9, 30, 38), (13, 52, 62), (24, 98, 106), (48, 142, 142), (92, 178, 170)])
    tie = rampa(z, [-10, 40, 250, 900, 1800, 2800, 4200], [(104, 122, 70), (126, 136, 80), (158, 152, 100), (186, 164, 118), (190, 150, 108), (172, 122, 88), (232, 222, 206)])
    fue = tie.mean(-1, keepdims=True) * np.array([.44, .43, .40]) + 8; c = np.where(ti[..., None], np.where(mx[..., None], tie, fue), mar); c = np.where(yu[..., None], c * .45 + np.array([206, 142, 78]) * .62, c)
    bo = lambda m, k: gaussian_filter((binary_dilation(m, iterations=k) & ~binary_erosion(m, iterations=k)).astype(np.float32), .8)
    b = bo(mx, 1)[..., None] * .55 * ti[..., None]; c = c * (1 - b) + np.array([244, 236, 216]) * b; b = bo(yu, 2)[..., None]; c = c * (1 - b) + np.array([255, 214, 128]) * b
    co = bo(ti, 1)[..., None] * .35; c = c * (1 - co) + np.array([190, 226, 214]) * co
    H, W = z.shape; yy, xx = np.mgrid[0:H, 0:W]; d = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]) / 330.0; d = np.clip(d, 0, 1); d = (d * d * (3 - 2 * d))[..., None]; c = c * d + np.array([9, 13, 15]) * (1 - d)
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(f, quality=94); return f


def textura_puuc():
    f = TEX / "mapa_puuc.jpg"
    if f.exists(): return f
    a = np.asarray(Image.open(D / "puuc_color.jpg").convert("RGB")).astype(np.float32) / 255; a = np.clip(a - np.percentile(a, .5, axis=(0, 1)) * .9, 0, 1); l = a @ np.array([.3, .5, .2], np.float32); l = np.clip(l / np.percentile(l, 99.3), 0, 1)
    v = np.clip((a[..., 1] - a[..., 0]) / (a.sum(-1) + 1e-3) * 7 + .45, 0, 1)[..., None]                       # vegetación con hoja
    seco = rampa(l, [0, .25, .5, .75, 1], [(30, 34, 22), (88, 84, 52), (140, 126, 84), (200, 182, 142), (246, 236, 214)]); verde = rampa(l, [0, .25, .5, .75, 1], [(18, 32, 18), (50, 80, 36), (98, 122, 60), (186, 180, 130), (246, 236, 214)])
    Image.fromarray(np.clip(seco * (1 - v) + verde * v, 0, 255).astype(np.uint8)).save(f, quality=94); return f


def relieve(nombre, z, ancho, alto, mat, paso=3, base=None):
    """Malla de altura con UV; z en unidades de escena. base: profundidad del bloque con paredes."""
    z = z[::paso, ::paso]; ny, nx = z.shape; x = np.linspace(0, ancho, nx); y = np.linspace(0, -alto, ny); X, Y = np.meshgrid(x, y); co = np.stack([X, Y, z], -1).reshape(-1, 3).astype(np.float32); v = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([v[:-1, :-1], v[1:, :-1], v[1:, 1:], v[:-1, 1:]], -1).reshape(-1, 4).astype(np.int32); me = bpy.data.meshes.new(nombre); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    uv = np.stack([X / ancho, 1 + Y / alto], -1).reshape(-1, 2)[q.ravel()].astype(np.float32); me.uv_layers.new(name="UV").data.foreach_set("uv", uv.ravel()); me.update(calc_edges=True); me.materials.append(mat); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    if base is not None:
        m2 = material("Corte del bloque", "estrato", 7, tinte=((.80, .72, .60), .7), relieve=1.2, bruma=False)
        for lin in (v[0], v[-1][::-1], v[:, 0][::-1], v[:, -1]):
            p = co[lin]; k = len(p); V = np.r_[p, np.c_[p[:, :2], np.full(k, base)]]; malla("Pared", V, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], m2)
    return o


def mat_mapa(ruta, rug=.85):
    m = bpy.data.materials.new(ruta.stem); m.use_nodes = True; N = Nodos(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; i = bpy.data.images.load(str(ruta)); N.pon(b.inputs["Base Color"], N.n("TexImage", dict(image=i, interpolation="Cubic"), Vector=N.n("TexCoord").outputs["UV"]).outputs[0]); b.inputs["Roughness"].default_value = rug; b.inputs["Specular IOR Level"].default_value = .2; return m


def fondo(color=(.012, .016, .018), f=1.0):
    w = bpy.data.worlds.new("Fondo"); bpy.context.scene.world = w; w.use_nodes = True; N = Nodos(w.node_tree); lp = N.n("LightPath").outputs["Is Camera Ray"]; w.node_tree.nodes["Background"].inputs[1].default_value = f
    N.pon(w.node_tree.nodes["Background"].inputs[0], N.mezcla(lp, (.34, .40, .44, 1), (*color, 1)))


def sol(al, az, e, ang=1.5, col=(1, .93, .82)):
    L = bpy.data.lights.new("Sol", "SUN"); L.energy = e; L.angle = math.radians(ang); L.color = col; o = bpy.data.objects.new("Sol", L); bpy.context.scene.collection.objects.link(o); al, az = math.radians(al), math.radians(az)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((math.sin(az) * math.cos(al), math.cos(az) * math.cos(al), math.sin(al))).to_track_quat("Z", "Y")


def toma_a():
    s = nueva(16); fondo(f=.9); sol(34, 318, 4.6); u = 100.0; z = np.load(D / "mexico_dem.npy").astype(np.float32); m_px = 1149.0; ti = np.asarray(Image.open(D / "tierra.png").convert("L")) > 127
    z = np.where(ti, np.clip(z, 2, None), np.clip(z, -5500, 0) * .10); z = gaussian_filter(z, 1.0) * EX_MX / m_px / u; relieve("México", z, 33.28, 23.04, mat_mapa(textura_mexico(), .7), 3); cam = camara(40); n = 96; p = lambda x, y, h=0: (x / u, -y / u, h); ux = p(*GEO["mexico"]["uxmal_px"])
    def cuadro(i, t):
        C = trayecto([(0, (16.3, -12.0)), (.5, (17.4, -12.2)), (2.5, (ux[0] + .3, ux[1] - .1)), (3.2, (ux[0], ux[1]))], t); d = math.exp(trayecto([(0, math.log(60)), (.5, math.log(55)), (2.6, math.log(9.5)), (3.2, math.log(6.2))], t)); a = math.radians(trayecto([(0, 24), (1.4, 32), (3.2, 46)], t)); mira(cam, (C[0] + .0, C[1] - d * math.sin(a), d * math.cos(a)), (C[0], C[1], .03))
    marcas = lambda i, t: dict(mexico=proyecta(cam, p(1500, 1150, .25)), yucatan=proyecta(cam, p(2870, 1290, .05)), uxmal=proyecta(cam, (*ux[:2], .02)), golfo=proyecta(cam, p(2150, 1180)))
    return "mapa_a", n, cuadro, marcas


def toma_b():
    s = nueva(16); fondo(f=.9); sol(30, 322, 5.6, 1.0); z = np.load(D / "puuc_dem.npy").astype(np.float32); z = gaussian_filter(z, 2.4); z = (z - 10) / 1000 * EX_PU; W, H = 64.0, 72.0; relieve("Puuc", z, W, H, mat_mapa(textura_puuc()), 2, base=-1.6); cam = camara(40); n = 126
    alt = lambda x, y: float(z[min(int(y / 40), z.shape[0] - 1), min(int(x / 40), z.shape[1] - 1)]); q = lambda m, e=0.0: (m[0] / 1000, -m[1] / 1000, alt(*m) + e); pu = GEO["puuc"]["lugares"]; ux = q(pu["Uxmal"])
    def cuadro(i, t):
        C = trayecto([(0, (33, -36, 0)), (1.6, (34, -37, 0)), (4.2, (ux[0], ux[1], ux[2]))], t); d = math.exp(trayecto([(0, math.log(112)), (1.5, math.log(74)), (4.2, math.log(15))], t)); a = math.radians(trayecto([(0, 46), (1.6, 56), (4.2, 62)], t)); g = math.radians(trayecto([(0, 0), (1.6, 14), (4.2, 38)], t)); mira(cam, (C[0] + d * math.sin(a) * math.sin(g), C[1] - d * math.sin(a) * math.cos(g), C[2] + d * math.cos(a)), C)
    marcas = lambda i, t: {k: proyecta(cam, q(v, .05)) for k, v in pu.items() if hasattr(v, "__len__") and len(v) == 2} | dict(sierrita=proyecta(cam, q((45000, 34500), .5)))
    return "mapa_b", n, cuadro, marcas


if __name__ == "__main__":
    a = argumentos(); nombre, n, cuadro, marcas = {"a": toma_a, "b": toma_b}[a.toma]()
    if a.guardar: cuadro(0, 0.0); guarda("mapa_mexico" if a.toma == "a" else "relieve_puuc")
    else: rinde(nombre, n, cuadro, a, marcas)
