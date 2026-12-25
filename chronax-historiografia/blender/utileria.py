"""Utilería de las tomas: mesa, máquina de escribir, lámpara, tintero, libros y papeles."""
import math
import random

import bpy  # debe cargarse antes que bmesh
import bmesh
from mathutils import Vector

from comun import *  # noqa: F403
from comun import _obj

CAOBA = lambda: madera("#5B2F18", "#1F0D07", "X", 0.30)
CAOBA_Z = lambda: madera("#5B2F18", "#1F0D07", "Z", 0.32)


def mesa(w, d, z=0.80, pos=(0, 0)):
    x0, y0 = pos
    caja((w, d, 0.045), (x0, y0, z - 0.0225), CAOBA(), 0.010, seg=3)
    caja((w - 0.22, d - 0.20, 0.003), (x0, y0, z - 0.0005), cuero("#2C3524", 0.55), 0.001)
    for s in (-1, 1):
        caja((0.012, d - 0.19, 0.0036), (x0 + s * (w / 2 - 0.115), y0, z - 0.0003), laton("#A9803A", 0.35), 0)
        caja((w - 0.21, 0.012, 0.0036), (x0, y0 + s * (d / 2 - 0.105), z - 0.0003), laton("#A9803A", 0.35), 0)
        caja((0.46, d - 0.06, 0.70), (x0 + s * (w / 2 - 0.26), y0, z - 0.40), CAOBA_Z(), 0.012)
    caja((w - 0.08, 0.03, 0.14), (x0, y0 - d / 2 + 0.05, z - 0.115), CAOBA(), 0.006)


def libro_suelto(g, h, w, mat, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, filetes=True):
    """libro cerrado y tendido: lomo hacia -Y"""
    e = vacio(pos, rot, padre)
    caja((h, w, g * 0.09), (0, 0, g * 0.045), mat, 0.0015, padre=e)
    caja((h, w, g * 0.09), (0, 0, g * 0.955), mat, 0.0015, padre=e)
    caja((h - 0.010, w - 0.010, g * 0.82), (0, 0.004, g * 0.5), canto(), 0, padre=e)
    l = cilindro(g / 2, h, (0, -w / 2 + 0.002, g / 2), mat, n=24, rot=(0, math.pi / 2, 0), padre=e)
    l.scale = (1, 0.42, 1)
    if filetes:
        for x in (-0.36, -0.30, 0.22, 0.36):
            f = cilindro(g / 2 + 0.0008, 0.0022, (x * h, -w / 2 + 0.002, g / 2), laton("#C99A45", 0.35), n=24, rot=(0, math.pi / 2, 0), padre=e)
            f.scale = (1, 0.42, 1)
    return e


COLORES = ["#5A1712", "#3B2012", "#6E4A26", "#1E2B20", "#8B6B40", "#24170F", "#7A2A18"]


def pila(pos, n, rng, giro=0.0, h=0.25, w=0.175):
    z = pos[2]
    for _ in range(n):
        g = rng.uniform(0.026, 0.05)
        e = rng.uniform(0.86, 1.06)
        libro_suelto(g, h * e, w * e, cuero(rng.choice(COLORES), 0.5), (pos[0] + rng.uniform(-0.01, 0.01), pos[1] + rng.uniform(-0.01, 0.01), z), (0, 0, giro + rng.uniform(-0.22, 0.22)))
        z += g + 0.0005
    return z


def lampara(pos, esc=1.0, color="#FFB25A", potencia=9.0):
    """lámpara de mesa con pantalla de vidrio ámbar"""
    e = vacio(pos)
    e.scale = (esc,) * 3
    L = laton("#B98A3C", 0.25)
    torno([(0, 0), (0.085, 0), (0.088, 0.010), (0.060, 0.022), (0.028, 0.034), (0.016, 0.055), (0.013, 0.10), (0.020, 0.13), (0.013, 0.16), (0.011, 0.34), (0.018, 0.355), (0, 0.36)], L, padre=e)
    v = Mat("pantalla").pon(color=hexa("#7A3410"), rug=0.22, luz=hexa("#D9681A"), brillo=0.55)
    torno([(0.036, 0.445), (0.070, 0.435), (0.115, 0.405), (0.150, 0.355), (0.158, 0.325)], v.m, padre=e)
    torno([(0.154, 0.322), (0.161, 0.326), (0.161, 0.334), (0.154, 0.336)], L, padre=e)
    torno([(0, 0.475), (0.012, 0.470), (0.016, 0.458), (0.037, 0.448), (0.037, 0.440)], L, padre=e)
    p = Vector(pos) + Vector((0, 0, 0.30 * esc))
    punto(p, potencia * esc * esc, 0.05 * esc, color)
    return e


def tintero(pos):
    vd = Mat("vidrio").pon(color=hexa("#1B2A33"), rug=0.06, espec=0.8, capa=0.8).m
    e = vacio(pos)
    caja((0.11, 0.075, 0.012), (0, 0, 0.006), laton("#A97F39", 0.3), 0.004, padre=e)
    caja((0.050, 0.050, 0.042), (-0.018, 0, 0.034), vd, 0.008, padre=e, seg=3)
    torno([(0.014, 0.055), (0.016, 0.060), (0.016, 0.068), (0.010, 0.070)], laton(), (-0.018, 0, 0), 24, padre=e)
    # pluma de ave
    p = vacio((-0.018, 0, 0.060), (0.0, 0.62, 0.5), e)
    tubo([(0.0008 * i, 0, 0.022 * i) for i in range(12)], 0.0013, liso("#E9DDC2", 0.6), padre=p)
    bm = bmesh.new()
    n = 26
    a = []
    for i in range(n + 1):
        s = i / n
        w = 0.021 * math.sin(math.pi * min(1, s * 0.92 + 0.08)) ** 0.6 * (1 - 0.25 * s)
        z = 0.065 + s * 0.20
        x = 0.0008 * z / 0.022
        a.append((bm.verts.new((x, -w, z + 0.012)), bm.verts.new((x, 0, z)), bm.verts.new((x, w * 0.7, z + 0.014))))
    for p0, p1 in zip(a, a[1:]):
        bm.faces.new((p0[0], p0[1], p1[1], p1[0]))
        bm.faces.new((p0[1], p0[2], p1[2], p1[1]))
    _obj("pluma", bm, liso("#DCCDAE", 0.8), padre=p)


def _ruta(n):
    r = IMG / n
    return r if r.exists() else None


def foto_papel(nombre, w, pos, giro=0.0, borde=0.008, curva=0.003, rug=0.34, prop=None):
    """fotografía o documento sobre la mesa; el tamaño sigue la proporción del archivo"""
    r = _ruta(nombre)
    if r:
        im = bpy.data.images.load(str(r), check_existing=True)
        prop = im.size[1] / im.size[0]
        m = imagen(r, rug, 0.0, 0.0, 0.25)
    else:
        prop, m = prop or 1.4, papel()
    h = w * prop
    if borde:
        hoja(w + 2 * borde, h + 2 * borde, papel("#F1E7CF", "#DCC9A0"), (pos[0], pos[1], pos[2]), (0, 0, giro), curva=curva)
    return hoja(w, h, m, (pos[0], pos[1], pos[2] + 0.0006), (0, 0, giro), curva=curva)


def hojas_sueltas(Z):
    """documentos y fotografías que rodean al libro en la escena 1"""
    foto_papel("doc_manuscrito.jpg", 0.21, (-0.60, -0.22, Z + 0.001), 0.20, 0.0, 0.004, 0.85)
    foto_papel("doc_disturnell.jpg", 0.30, (0.46, -0.26, Z + 0.001), -0.24, 0.0, 0.004, 0.85)
    foto_papel("mesa_tren.jpg", 0.155, (-0.31, -0.20, Z + 0.004), -0.16, 0.007, 0.0035)
    foto_papel("mesa_catedral.jpg", 0.15, (-0.24, -0.33, Z + 0.007), 0.13, 0.007, 0.003)
    foto_papel("mesa_zapata.jpg", 0.10, (-0.45, -0.31, Z + 0.006), 0.28, 0.006, 0.003)
    # lupa
    L = laton("#B98A3C", 0.22)
    c = (0.38, -0.33, Z + 0.012)
    tubo([(c[0] + 0.036 * math.cos(a), c[1] + 0.036 * math.sin(a), c[2]) for a in (2 * math.pi * i / 40 for i in range(40))], 0.0035, L, cerrado=True)
    cilindro(0.006, 0.09, (c[0] + 0.082, c[1] - 0.018, c[2]), liso("#1C0F09", 0.3, capa=0.5), rot=(0, math.pi / 2, -0.22), bisel=0.002)
    v = Mat("lente").pon(color=(1, 1, 1, 1), rug=0.0, trans=1.0)
    v.b.inputs["IOR"].default_value = 1.18
    torno([(0, 0.004), (0.018, 0.0032), (0.034, 0), (0.018, -0.0032), (0, -0.004)], v.m, c, 32)


def maquina(pos, giro=0.0, papel_img="hoja_mecanografiada.jpg"):
    """máquina de escribir de principios del siglo XX, genérica; devuelve la función que anima el tecleo"""
    e = vacio(pos, (0, 0, giro))
    N = Mat("esmalte").pon(color=hexa("#0E0C0B"), rug=0.22, capa=0.6).m
    A = liso("#8E8B84", 0.28, 1.0)
    L = laton("#B98A3C", 0.3)
    G = liso("#171412", 0.7)
    # chasis
    perfil = [(-0.155, 0.012), (0.165, 0.012), (0.165, 0.135), (0.08, 0.150), (0.045, 0.150), (-0.02, 0.060), (-0.155, 0.040)]
    for s in (-1, 1):
        o = extruye(perfil, 0.016, N, (s * 0.165, 0, 0), (0, 0, math.pi / 2), e, 0.003)
    caja((0.34, 0.32, 0.014), (0, 0.005, 0.014), N, 0.005, padre=e)
    caja((0.32, 0.015, 0.045), (0, -0.150, 0.030), N, 0.005, padre=e)
    caja((0.32, 0.075, 0.020), (0, 0.075, 0.140), N, 0.006, padre=e)
    caja((0.32, 0.012, 0.10), (0, 0.155, 0.085), N, 0.004, padre=e)
    for s in (-1, 1):
        for y in (-0.13, 0.14):
            cilindro(0.016, 0.014, (s * 0.15, y, 0.007), G, padre=e, n=20)
    texto("CHRONAX", 0.020, L, (0, -0.1580, 0.031), (math.pi / 2, 0, 0), e, prof=0.0006)
    # abanico de tipos
    for i in range(31):
        a = math.radians(-66 + 132 * i / 30)
        p0 = Vector((0.098 * math.sin(a), 0.020 - 0.086 * math.cos(a) + 0.03, 0.086 + 0.018 * (1 - math.cos(a))))
        p1 = Vector((0.026 * math.sin(a), 0.062, 0.108))
        tubo([p0, (p0 + p1) / 2 + Vector((0, 0, 0.004)), p1], 0.0012, A, padre=e, res=2)
    tubo([(0.104 * math.sin(a), 0.050 - 0.090 * math.cos(a), 0.088 + 0.018 * (1 - math.cos(a))) for a in (math.radians(-72 + 144 * i / 30) for i in range(31))], 0.005, N, padre=e)
    # teclado
    LETRAS = ["1234567890", "QWERTYUIOP", "ASDFGHJKLÑ", "ZXCVBNM,.-"]
    marf = liso("#E9DEC4", 0.35, capa=0.7)
    tinta = liso("#1A120C", 0.6)
    teclas = []
    for f, fila in enumerate(LETRAS):
        y, z = -0.045 - f * 0.027, 0.078 - f * 0.013
        for i, ch in enumerate(fila):
            x = -0.123 + i * 0.0262 + f * 0.0062
            k = vacio((x, y, z), (0.18, 0, 0), e)
            cilindro(0.0102, 0.0036, (0, 0, 0), marf, padre=k, n=24, bisel=0.0008)
            torno([(0.0100, -0.0022), (0.0114, -0.0018), (0.0114, 0.0020), (0.0101, 0.0026)], A, n=24, padre=k)
            texto(ch, 0.0125, tinta, (0, 0, 0.0019), padre=k, fuente="IBMPlexMono-Regular.ttf", prof=0.0001)
            tubo([(0, 0, -0.002), (0, 0.006, -0.018), (0, 0.05, -0.026)], 0.0011, A, padre=k, res=2)
            teclas.append((k, z))
    b = caja((0.155, 0.014, 0.008), (0, -0.153, 0.062 - 0.024), G, 0.003, padre=e)
    # carro
    c = vacio((0.02, 0.098, 0.176), padre=e)
    cilindro(0.0185, 0.30, (0, 0, 0), G, padre=c, rot=(0, math.pi / 2, 0), n=40)
    for s in (-1, 1):
        cilindro(0.0165, 0.018, (s * 0.176, 0, 0), liso("#120E0C", 0.35, capa=0.5), padre=c, rot=(0, math.pi / 2, 0), n=28, bisel=0.003)
        cilindro(0.006, 0.05, (s * 0.155, 0, 0), A, padre=c, rot=(0, math.pi / 2, 0), n=16)
        caja((0.006, 0.062, 0.05), (s * 0.150, 0.004, -0.004), N, 0.003, padre=c)
    caja((0.31, 0.008, 0.012), (0, -0.026, 0.004), A, 0.002, padre=c)
    cilindro(0.0045, 0.29, (0, -0.017, 0.017), A, padre=c, rot=(0, math.pi / 2, 0), n=16)
    for x in (-0.07, 0.07):
        cilindro(0.0085, 0.022, (x, -0.0165, 0.018), G, padre=c, rot=(0, math.pi / 2, 0), n=20)
    tubo([(-0.150, -0.02, 0.0), (-0.172, -0.045, 0.006), (-0.176, -0.085, 0.012)], 0.0028, A, padre=c)
    # hoja que sale del rodillo
    r = _ruta(papel_img)
    hj = hoja(0.205, 0.215, imagen(r, 0.85) if r else papel(), (0, 0.030, 0.122), (math.radians(90 - 13), 0, 0), c, curva=0.004, n=10)
    # carretes de cinta
    for s in (-1, 1):
        cilindro(0.030, 0.010, (s * 0.105, 0.052, 0.156), N, padre=e, n=32, bisel=0.002)
        cilindro(0.010, 0.014, (s * 0.105, 0.052, 0.158), A, padre=e, n=20)
    rng = random.Random(12)
    golpes = [0.12 + 0.155 * k + rng.uniform(-0.03, 0.03) for k in range(40)]
    cuales = [rng.randrange(len(teclas)) for _ in golpes]

    def anima(t):
        for k, z in teclas:
            k.location.z = z
        n = 0
        for g, q in zip(golpes, cuales):
            if t > g:
                n += 1
            d = (t - g) / 0.07
            if -1 < d < 1:
                k, z = teclas[q]
                k.location.z = z - 0.007 * (1 - d * d)
        c.location.x = 0.045 - 0.0026 * n

    anima(0)
    return anima


def fila_libros(largo, alto, prof, semilla):
    """una hilera de libros como una sola malla, con UV para los filetes del lomo"""
    r = random.Random(semilla)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    x = 0.0
    while x < largo - 0.02:
        g = r.uniform(0.018, 0.055)
        if r.random() < 0.04:
            x += r.uniform(0.03, 0.10)
            continue
        if x + g > largo:
            break
        h, p = alto * r.uniform(0.70, 0.93), prof * r.uniform(0.75, 0.98)
        inc = r.uniform(-0.03, 0.03) if r.random() < 0.8 else r.uniform(0.08, 0.16)
        n = 5
        perf = [(x + g * i / n, -p - 0.007 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(x + g, 0), (x, 0)]
        ab = [bm.verts.new((a, b, 0)) for a, b in perf]
        ar = [bm.verts.new((a + inc * h, b, h)) for a, b in perf]
        k = len(perf)
        for i in range(k):
            f = bm.faces.new((ab[i], ab[(i + 1) % k], ar[(i + 1) % k], ar[i]))
            f.smooth = i < n
            for l, v in zip(f.loops, (0, 0, 1, 1)):
                l[uv].uv = (0.5, v if i < n else 0.5)
        f = bm.faces.new(ar)
        for l in f.loops:
            l[uv].uv = (0.5, 0.5)
        x += g + 0.0015
    me = bpy.data.meshes.new("fila")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(lomo())
    return me
