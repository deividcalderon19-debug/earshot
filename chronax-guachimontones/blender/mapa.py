"""Mapa 3D. Toma a: occidente de México, con Jalisco y Nayarit. Toma b: relieve de los valles entre el volcán de Tequila y Teuchitlán.

Elevación: Terrain Tiles de AWS (SRTM, GMTED2010, ETOPO1). Límites: Natural Earth. Imagen: Copernicus Sentinel-2, 23 de octubre de 2024. Ver fuentes_y_creditos.md.
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comun import *
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_erosion, binary_dilation

D = RAIZ / "datos"; GEO = json.loads((D / "geo.json").read_text()); EX_A, EX_B = 9.0, 1.7          # exageración vertical de cada toma
LAT = 20.69; M_PX = 156543.03 * math.cos(math.radians(LAT)) / 2 ** GEO["occidente"]["z"]


def rampa(v, xs, cs): return np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1)


def textura_occidente():
    f = TEX / "mapa_occidente.jpg"
    if f.exists(): return f
    z = np.load(D / "occidente_dem.npy").astype(np.float32); ti, es, ja, na = (np.asarray(Image.open(D / n).convert("L")) > 127 for n in ("tierra.png", "estados.png", "jalisco.png", "nayarit.png"))
    mar = rampa(gaussian_filter(z, 2), [-5000, -3000, -1200, -200, -60, 0], [(8, 16, 20), (11, 26, 32), (15, 44, 52), (24, 78, 86), (44, 112, 114), (84, 148, 142)])
    tie = rampa(z, [-10, 40, 400, 1200, 2000, 2800, 4200], [(96, 112, 66), (118, 128, 76), (146, 144, 92), (176, 160, 112), (186, 150, 108), (170, 124, 90), (232, 222, 206)])
    fue = tie.mean(-1, keepdims=True) * np.array([.50, .48, .44]) + 8; c = np.where(ti[..., None], np.where((ja | na)[..., None], tie, fue), mar); c = np.where((ja & ti)[..., None], c * .55 + np.array([186, 104, 62]) * .50, c); c = np.where((na & ti)[..., None], c * .70 + np.array([120, 128, 82]) * .34, c)
    bo = lambda m, k: gaussian_filter((binary_dilation(m, iterations=k) & ~binary_erosion(m, iterations=k)).astype(np.float32), .8)
    for m, k, col, op in ((es, 1, (214, 204, 180), .26), (na, 2, (236, 226, 200), .75), (ja, 2, (250, 236, 206), .95)): b = bo(m, k)[..., None] * op * ti[..., None]; c = c * (1 - b) + np.array(col) * b
    co = bo(ti, 1)[..., None] * .35; c = c * (1 - co) + np.array([190, 214, 204]) * co
    H, W = z.shape; yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]) / 300.0, 0, 1); d = (d * d * (3 - 2 * d))[..., None]; c = c * d + np.array([9, 12, 13]) * (1 - d)
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(f, quality=94); return f


def relieve(nombre, z, ancho, alto, mat, paso=3, base=None):
    """Malla de altura con UV; z en unidades de escena. base: profundidad del bloque con paredes."""
    z = z[::paso, ::paso]; ny, nx = z.shape; x = np.linspace(0, ancho, nx); y = np.linspace(0, -alto, ny); X, Y = np.meshgrid(x, y); co = np.stack([X, Y, z], -1).reshape(-1, 3).astype(np.float32); v = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([v[:-1, :-1], v[1:, :-1], v[1:, 1:], v[:-1, 1:]], -1).reshape(-1, 4).astype(np.int32); me = bpy.data.meshes.new(nombre); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    uv = np.stack([X / ancho, 1 + Y / alto], -1).reshape(-1, 2)[q.ravel()].astype(np.float32); me.uv_layers.new(name="UV").data.foreach_set("uv", uv.ravel()); me.update(calc_edges=True); me.materials.append(mat); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    if base is not None:
        m2 = material("Canto del bloque", "relleno", 7, tinte=((.60, .62, .62), 1.0), relieve=1.0, bruma=False)
        for lin in (v[0], v[-1][::-1], v[:, 0][::-1], v[:, -1]): p = co[lin]; k = len(p); malla("Pared", np.r_[p, np.c_[p[:, :2], np.full(k, base)]], [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], m2)
    return o


def mat_mapa(ruta, rug=.85, sat=1.0, val=1.0):
    m = bpy.data.materials.new(ruta.stem); m.use_nodes = True; N = Nodos(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; i = bpy.data.images.load(str(ruta)); c = N.n("TexImage", dict(image=i, interpolation="Cubic"), Vector=N.n("TexCoord").outputs["UV"]).outputs[0]
    N.pon(b.inputs["Base Color"], N.n("HueSaturation", Color=c, Saturation=sat, Value=val).outputs[0]); b.inputs["Roughness"].default_value = rug; b.inputs["Specular IOR Level"].default_value = .15; return m


def fondo(color=(.010, .012, .013), f=1.0):
    w = bpy.data.worlds.new("Fondo"); bpy.context.scene.world = w; w.use_nodes = True; N = Nodos(w.node_tree); lp = N.n("LightPath").outputs["Is Camera Ray"]; w.node_tree.nodes["Background"].inputs[1].default_value = f
    N.pon(w.node_tree.nodes["Background"].inputs[0], N.mezcla(lp, (.34, .40, .46, 1), (*color, 1)))


def sol(al, az, e, ang=1.5, col=(1, .90, .76)):
    L = bpy.data.lights.new("Sol", "SUN"); L.energy = e; L.angle = math.radians(ang); L.color = col; o = bpy.data.objects.new("Sol", L); bpy.context.scene.collection.objects.link(o); al, az = math.radians(al), math.radians(az)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((math.sin(az) * math.cos(al), math.cos(az) * math.cos(al), math.sin(al))).to_track_quat("Z", "Y")


def toma_a():
    nueva(16); fondo(f=.9); sol(32, 305, 5.0); u = 100.0; z = np.load(D / "occidente_dem.npy").astype(np.float32); ti = np.asarray(Image.open(D / "tierra.png").convert("L")) > 127; H, W = z.shape
    z = np.where(ti, np.clip(z, 2, None), np.clip(z, -5500, 0) * .10); z = gaussian_filter(z, 1.2) * EX_A / M_PX / u; relieve("Occidente de México", z, W / u, H / u, mat_mapa(textura_occidente(), .75), 3); cam = camara(40); n = 90; L = GEO["occidente"]["lugares"]; g = L["Guachimontones"]; g = (g[0] / u, -g[1] / u)
    alt = lambda m: float(z[int(m[1]), int(m[0])])
    def cuadro(i, t):
        C = trayecto([(0, (g[0] - .5, g[1] + .6)), (.9, (g[0] - .3, g[1] + .35)), (3.0, (g[0], g[1] + .05))], t); d = math.exp(trayecto([(0, math.log(25)), (.9, math.log(21)), (2.4, math.log(9.0)), (3.0, math.log(7.4))], t)); a = math.radians(trayecto([(0, 16), (3.0, 44)], t)); mira(cam, (C[0], C[1] - d * math.sin(a), d * math.cos(a) + .1), (C[0], C[1], .10))
    marcas = {k: (v[0] / u, -v[1] / u, alt(v) + .01) for k, v in L.items()} | dict(Jalisco=((g[0] + .35), g[1] - 1.05, .2), Nayarit=(g[0] - 2.05, g[1] + 1.35, .2), Pacifico=(g[0] - 4.3, g[1] - 1.5, 0))
    return "mapa_a", n, cuadro, marcas


def toma_b():
    nueva(16); fondo(f=.9); sol(30, 250, 7.4, 1.0); z = np.load(D / "valles_dem.npy").astype(np.float32); G = GEO["valles"]; W, H = G["ancho"] / 1000, G["alto"] / 1000; z0 = 1180; z = (gaussian_filter(z, .9) - z0) / 1000 * EX_B; relieve("Valles de Jalisco", z, W, H, mat_mapa(D / "valles_color.jpg", sat=1.0, val=1.75), 2, base=-1.6); cam = camara(40); n = 120
    alt = lambda m: float(z[min(int(m[1] / 30), z.shape[0] - 1), min(int(m[0] / 30), z.shape[1] - 1)]); q = lambda m, e=0.0: (m[0] / 1000, -m[1] / 1000, alt(m) + e); L = G["lugares"]; s, v = np.array(q(L["Guachimontones"])), np.array(q(L["Volcán de Tequila"])); med = s * .58 + v * .42
    def cuadro(i, t):
        C = trayecto([(0, (*(med[:2] + (0, 1.0)), .4)), (1.5, (*(med[:2] + (.1, .3)), .5)), (4.0, (*(s * .80 + v * .20)[:2], .55))], t); d = math.exp(trayecto([(0, math.log(70)), (1.3, math.log(43)), (4.0, math.log(25))], t)); a = math.radians(trayecto([(0, 30), (1.5, 48), (4.0, 61)], t)); g = math.radians(trayecto([(0, 0), (1.5, 7), (4.0, 16)], t)); mira(cam, (C[0] + d * math.sin(a) * math.sin(g), C[1] - d * math.sin(a) * math.cos(g), C[2] + d * math.cos(a)), C)
    return "mapa_b", n, cuadro, {k: q(x, .03) for k, x in L.items()}


if __name__ == "__main__":
    a = argumentos(); nombre, n, cuadro, marcas = {"a": toma_a, "b": toma_b}[a.toma]()
    if a.guardar: cuadro(0, 0.0); guarda("mapa_occidente" if a.toma == "a" else "mapa_valles")
    else:
        if not a.salida: (RENDER / nombre).mkdir(parents=True, exist_ok=True); (RENDER / nombre / "puntos.json").write_text(json.dumps(marcas, ensure_ascii=False))
        rinde(nombre, n, cuadro, a)
