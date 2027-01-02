"""Tomas del Círculo 2. Uso: python blender/tomas.py --toma grua|planta|ascenso|corte|patio [--cuadros a:b:paso] [--muestras n] [--escala %] [--guardar]

  grua      parte de la cámara de la foto Guachimontones018, rodea el conjunto y sube hasta la vista cenital
  planta    un solo cuadro cenital de gran tamaño, desde la misma posición en que termina la grúa
  ascenso   recorrido a ras de los escalones, con pausa en el descanso
  corte     sección didáctica del cuerpo superior, con la huella y la silueta de un posible poste
  patio     mirada desde el patio, a 1.60 m del suelo
"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from sitio import *
import sitio

# Cámara de la fotografía, resuelta por mínimos cuadrados con cinco bordes del altar y la cima del volcán de Tequila
FOTO = dict(az=161.8, r=52.35, z=3.39, rumbo=12.68, f=1572.8, alto=1277, dx=-601, dy=32.3)
AZ_V = math.degrees(math.atan2(V[0], V[1])) % 360               # rumbo que queda arriba en la vista cenital


def grua(cam):
    F = FOTO; l0 = F["f"] / F["alto"] * 36; a0 = math.radians(F["rumbo"]); p0 = np.array(rad(F["az"], F["r"], 0, F["z"])); d0 = np.array([math.sin(a0), math.cos(a0), 0]); n = 216
    def cuadro(i, t):
        t = max(t - .45, 0); u = suave5(t / 6.3)
        az = trayecto([(0, F["az"]), (1.2, 167), (4.0, 214), (6.3, AZ_V + 180)], t); z = math.exp(trayecto([(0, math.log(F["z"])), (1.0, math.log(5.2)), (2.6, math.log(24)), (4.4, math.log(104)), (6.3, math.log(ALTO_CENIT))], t)); r = trayecto([(0, F["r"]), (1.2, 57), (2.6, 78), (4.4, 62), (6.3, .02)], t)
        b = suave(t / 2.0); T = (p0 + d0 * 50) * (1 - b) + np.array([0, 0, 4.0 * (1 - u)]) * b; cam.data.lens = trayecto([(0, l0), (1.8, 33), (6.3, LENTE_CENIT)], t)
        cam.data.shift_x = F["dx"] / F["alto"] * (1 - suave(t / 1.7)); cam.data.shift_y = F["dy"] / F["alto"] * (1 - suave(t / 1.7)) - 100 / 1920 * paso(t, 3.2, 6.3)
        P = rad(az, r, 0, z); k = paso(t, 4.4, 6.0); el = math.atan2(z, r); arr = Vector((0, 0, 1)).lerp(Vector((math.sin(math.radians(az + 180)), math.cos(math.radians(az + 180)), 0)), k); mira_arriba(cam, P, T, arr)
    return n, cuadro


def ascenso(cam, corte_ini=None):
    """Recorrido por el lado sur-suroeste. t = 0 corresponde al arranque de la escena 5."""
    n = 216; az = lambda t: trayecto([(0, 206), (1.4, 202), (4.2, 194), (5.6, 186), (7.2, 181)], t)
    def cuadro(i, t):
        # r: distancia al eje; h: altura sobre la superficie
        r = trayecto([(0, 27.5), (1.15, 21.6), (3.35, 9.6), (4.20, 8.9), (5.25, 6.3), (6.3, 7.6), (7.2, 8.4)], t); base = trayecto([(0, 0), (1.15, .0), (3.35, N1 * HE), (4.2, N1 * HE + .03), (5.25, 9.6), (6.3, 10.9), (7.2, 11.2)], t); h = trayecto([(0, 1.5), (1.15, 1.25), (3.35, 1.20), (4.2, 1.30), (5.25, 1.5), (6.3, 1.5), (7.2, 1.45)], t)
        P = rad(az(t), r, 0, base + h); rt, zt = trayecto([(0, (6, 5.6)), (1.15, (9, 5.6)), (3.35, (3.6, 9.2)), (4.2, (3.0, 9.6)), (5.25, (0, 10.1)), (6.3, (0, 9.6)), (7.2, (0, 9.25))], t); cam.data.lens = trayecto([(0, 24), (1.15, 22), (4.2, 23), (7.2, 30)], t); cam.data.shift_y = 0; mira(cam, P, rad(az(t), rt, 0, zt), 0)
    return n, cuadro


def seccion(mats):
    """Cara del corte, rastro del poste en el eje y silueta translúcida. Ni la profundidad ni la altura están documentadas: ambas se desvanecen."""
    E = escalones(); pf = []
    for i in range(N1, N1 + N2): r = E[i][0] - .16; r2 = (E[i + 1][0] - .16) if i + 1 < N1 + N2 else 0; z = E[i][1]; pf += [(r, z), (r, z + HE * BORD), (r2, z + HE)] if r2 else [(r, z), (r, z + HE * BORD), (r * .5, z + HE * .9), (0, z + HE)]
    iz = [(-x, z) for x, z in pf]; de = [(x, z) for x, z in pf][::-1]; cont = iz + de[1:]; ang = math.atan2(CORTE[1], CORTE[0]) - math.pi / 2; ca, sa = math.cos(ang), math.sin(ang); g = lambda x, y, z: (x * ca - y * sa, x * sa + y * ca, z)
    m = material("Relleno", "relleno", 2.6, relieve=2.0, rug=.97, bruma=False, brillo=1.2, tinte=((.86, 1.22, 1.62), 1.0)); N = Nodos(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; c = b.inputs["Base Color"].links[0].from_socket; s = N.n("SeparateXYZ", Vector=N.n("NewGeometry").outputs["Position"]); co = N.n("TexCoord").outputs["Object"]
    x = N.mate("ADD", N.mate("MULTIPLY", s.outputs[0], ca), N.mate("MULTIPLY", s.outputs[1], sa)); q = N.n("TexNoise", Vector=co, Scale=3.2, Detail=6.0).outputs[0]; an = N.mate("ADD", .21, N.mate("MULTIPLY", N.mate("SUBTRACT", q, .5), .10))
    f = N.mate("SUBTRACT", 1.0, N.mate("MULTIPLY", N.mate("SUBTRACT", N.mate("ABSOLUTE", x), an), 14.0, limita=True)); f = N.mate("MULTIPLY", f, N.mate("DIVIDE", N.mate("SUBTRACT", s.outputs[2], H_ALTAR - 1.35), 1.0, limita=True)); N.pon(b.inputs["Base Color"], N.mezcla(N.mate("MULTIPLY", f, .86), c, (.030, .021, .016, 1)))
    V_ = [g(px, -.004, z) for px, z in cont]; malla("Cara del corte", V_, [tuple(range(len(V_)))], m)
    a_ = np.linspace(math.pi, 2 * math.pi, 90); malla("Piso del corte", [g(0, 0, N1 * HE + .012)] + [g((R_SUP + .25) * math.cos(x), (R_SUP + .25) * math.sin(x), N1 * HE + .012) for x in a_], [(0, i, i + 1) for i in range(1, 90)], material("Relleno del piso", "relleno", 2.1, relieve=2.0, rug=.97, bruma=False, brillo=.95, tinte=((.86, 1.18, 1.50), 1.0)))
    w = bpy.data.materials.new("Silueta de madera"); w.use_nodes = True; N = Nodos(w.node_tree); b = w.node_tree.nodes["Principled BSDF"]; co = N.n("TexCoord").outputs["Object"]; fib = N.n("TexNoise", Vector=N.n("Mapping", Vector=co, Scale=(16, 16, .7)).outputs[0], Scale=1.6, Detail=6.0).outputs[0]
    N.pon(b.inputs["Base Color"], N.mezcla(fib, (.16, .075, .030, 1), (.72, .42, .20, 1))); b.inputs["Roughness"].default_value = .7; b.inputs["Emission Color"].default_value = (1.0, .62, .28, 1); b.inputs["Emission Strength"].default_value = .22
    z = N.n("SeparateXYZ", Vector=N.n("NewGeometry").outputs["Position"]).outputs[2]; baja = N.mate("DIVIDE", N.mate("SUBTRACT", z, H_ALTAR - 1.25), .95, limita=True); sube = N.mate("DIVIDE", N.mate("SUBTRACT", H_ALTAR + 3.5, z), 2.6, limita=True); val = N.n("Value"); val.outputs[0].default_value = 0.0
    lw = N.n("LayerWeight", Blend=.35).outputs["Facing"]; al = N.mate("MULTIPLY", N.mate("MULTIPLY", N.mate("MULTIPLY", baja, sube), val.outputs[0]), N.mate("ADD", .50, N.mate("MULTIPLY", lw, .45)))
    N.pon(w.node_tree.nodes["Material Output"].inputs["Surface"], N.n("MixShader", _0=al, _1=N.n("BsdfTransparent").outputs[0], _2=b.outputs[0]).outputs[0])
    B = Bloques(); B.cilindro((0, 0), .185, H_ALTAR - 1.3, H_ALTAR + 3.6, 40, tapa=False); o = B.objeto("Silueta del poste", w, suave=True); o.visible_shadow = False
    return val


def corte(cam, val):
    n = 201; _, asc = ascenso(cam); asc(0, 7.2); p0 = np.array(cam.location); l0 = cam.data.lens
    def cuadro(i, t):
        az = trayecto([(0, 181), (3.0, 186), (6.7, 193)], t); r = trayecto([(0, 8.4), (1.2, 11.2), (3.0, 11.8), (6.7, 10.6)], t); z = trayecto([(0, 12.65), (1.2, 11.7), (3.0, 11.0), (6.7, 10.7)], t); zt = trayecto([(0, 9.25), (1.2, 9.5), (3.0, 10.05), (6.7, 10.3)], t); cam.data.lens = trayecto([(0, 30), (1.2, 31), (6.7, 33)], t); mira(cam, rad(az, r, 0, z), (0, 0, zt)); val.outputs[0].default_value = paso(t, 2.15, 2.75)
    return n, cuadro


def patio(cam):
    n = 120
    def cuadro(i, t):
        r = 33.6 - 1.05 * t; b = math.sin(t * 2 * math.pi * 1.9) * .016; cam.data.lens = 21; cam.data.shift_y = 0; mira(cam, rad(199 - 1.0 * t, r, 0, 1.60 + b), (0, 0, trayecto([(0, 3.2), (1.5, 5.6), (4, 7.4)], t)))
    return n, cuadro


if __name__ == "__main__":
    a = argumentos(); k = a.toma; s = nueva(a.muestras or 12, "AgX - Medium High Contrast"); s.view_settings.exposure = .18; mats, _ = construye(corte=k == "corte"); tarde(); cam = camara(30)
    if k == "ascenso": s.render.use_motion_blur = True; s.render.motion_blur_shutter = .35
    if k == "corte": n, cuadro = corte(cam, seccion(mats))
    elif k == "planta":
        n = 1; s.render.resolution_x, s.render.resolution_y = 2160, 3840
        def cuadro(i, t): grua(cam)[1](215, 7.2); cam.data.lens = 24.0; cam.data.shift_y = 0
    else: n, cuadro = dict(grua=grua, ascenso=ascenso, patio=patio)[k](cam)
    if a.guardar: cuadro(0, 0.0); guarda("circulo2_corte" if k == "corte" else "circulo2_la_iguana")
    else: rinde(k, n, cuadro, a)
