"""Reconstrucciones interpretativas modeladas con campos de distancia: chac mool y atlante.

Se basan en rasgos generales de las esculturas de Chichén Itzá y Tula; no son copias métricas.
  python3 tools/esculpir.py chacmool|atlante [resolución]
"""
import pathlib, sys
import numpy as np, trimesh
from scipy import ndimage as nd
from skimage.measure import marching_cubes
R = pathlib.Path(__file__).resolve().parent.parent; OUT = R / "fuentes/esculturas"; OUT.mkdir(parents=True, exist_ok=True)
A = lambda *v: np.array(v, np.float32)

class Campo:
    def __init__(s, lo, hi, r):
        s.lo, s.r = A(*lo), r; n = [int(np.ceil((b - a) / r)) for a, b in zip(lo, hi)]
        g = np.meshgrid(*[a + r * np.arange(k, dtype=np.float32) for a, k in zip(lo, n)], indexing="ij"); s.x, s.y, s.z = g; s.d = np.full(n, 9, np.float32)
    def esf(s, c, q): q = np.broadcast_to(A(*q) if np.ndim(q) else np.float32(q), 3); k = np.sqrt(((s.x - c[0]) / q[0]) ** 2 + ((s.y - c[1]) / q[1]) ** 2 + ((s.z - c[2]) / q[2]) ** 2); return (k - 1) * float(min(q))
    def cap(s, a, b, ra, rb=None, ap=(1, 1, 1)):
        a, b = A(*a), A(*b); rb = ra if rb is None else rb; e = b - a; px, py, pz = s.x - a[0], s.y - a[1], s.z - a[2]
        h = np.clip((px * e[0] + py * e[1] + pz * e[2]) / (e @ e), 0, 1); return np.sqrt(((px - h * e[0]) / ap[0]) ** 2 + ((py - h * e[1]) / ap[1]) ** 2 + ((pz - h * e[2]) / ap[2]) ** 2) - (ra + (rb - ra) * h)
    def caja(s, c, m, red=.01, rot=None):
        p = [s.x - c[0], s.y - c[1], s.z - c[2]]
        if rot: i, j, a = rot; ca, sa = np.cos(a), np.sin(a); p[i], p[j] = ca * p[i] + sa * p[j], -sa * p[i] + ca * p[j]
        q = [np.abs(v) - (k - red) for v, k in zip(p, m)]; return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(*q[:2]), q[2]), 0) - red
    def cil(s, c, eje, rad, m, red=.008):
        p = [s.x - c[0], s.y - c[1], s.z - c[2]]; h = p.pop(eje); a, b = np.hypot(*p) - (rad - red), np.abs(h) - (m - red); return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - red
    def une(s, d, k=.02): h = np.clip(.5 + .5 * (s.d - d) / k, 0, 1); s.d = s.d * (1 - h) + d * h - k * h * (1 - h)
    def quita(s, d, k=.01): h = np.clip(.5 - .5 * (s.d + d) / k, 0, 1); s.d = s.d * (1 - h) - d * h + k * h * (1 - h)
    def surco(s, d, prof=.008, ancho=.006): s.d = s.d + prof * np.exp(-(d / ancho) ** 2)
    def ruido(s, esc, amp, sem):
        r = np.random.default_rng(sem); n = [max(3, int(k * s.r / esc) + 3) for k in s.d.shape]; g = r.normal(size=n).astype(np.float32)
        z = nd.zoom(g, [k / m for k, m in zip(s.d.shape, n)], order=1); s.d = s.d + amp * z[tuple(slice(0, k) for k in s.d.shape)]
    def guarda(s, nombre, alto):
        lleno = (s.d < 0).astype(np.float32); f = .5 * nd.gaussian_filter(lleno, .035 / s.r) + .5 * nd.gaussian_filter(lleno, .09 / s.r)
        v, c, n, _ = marching_cubes(s.d, 0, spacing=(s.r,) * 3); ao = nd.map_coordinates(f, (v / s.r).T, order=1); ao = np.clip(1.32 - 1.35 * (ao - .28), .16, 1.05)
        v += s.lo; m = trimesh.Trimesh(v, c, process=False); p = m.split(only_watertight=False); m = max(p, key=lambda q: len(q.faces)) if len(p) > 1 else m
        idx = trimesh.proximity.cKDTree(v).query(m.vertices)[1]; ao = ao[idx]
        m.vertices[:, 1] -= m.vertices[:, 1].min(); m.vertices *= alto / m.vertices[:, 1].max(); q = (np.clip(ao, 0, 1) * 255).astype(np.uint8); m.visual.vertex_colors = np.stack([q, q, q, np.full_like(q, 255)], 1)
        m.export(OUT / f"{nombre}.glb"); print(nombre, len(m.faces), m.bounds.round(2).tolist())

def rostro(f, c, e, ojos=True):
    """Rostro frontal (+z) centrado en c con escala e."""
    x, y, z = c; P = lambda a, b, d: (x + a * e, y + b * e, z + d * e)
    f.une(f.cap(P(0, .20, .90), P(0, -.14, 1.10), .10 * e, .17 * e), .05 * e); f.une(f.cap(P(-.13, -.16, .98), P(.13, -.16, .98), .10 * e), .04 * e)   # nariz
    f.une(f.cap(P(-.50, .36, .82), P(-.10, .32, .96), .11 * e), .08 * e); f.une(f.cap(P(.50, .36, .82), P(.10, .32, .96), .11 * e), .08 * e)            # arco de las cejas
    for s in (-1, 1):
        f.quita(f.esf(P(s * .39, .10, 1.02), (.27 * e, .15 * e, .20 * e)), .04 * e); f.une(f.esf(P(s * .39, .09, .83), (.215 * e, .105 * e, .10 * e)), .01 * e)   # ojos
        f.une(f.esf(P(s * .52, -.24, .74), .20 * e), .16 * e)                                         # pómulos
    f.une(f.esf(P(0, -.47, .80), (.36 * e, .22 * e, .20 * e)), .08 * e)                                # hocico
    f.une(f.cap(P(-.27, -.42, .93), P(.27, -.42, .93), .080 * e), .03 * e); f.une(f.cap(P(-.22, -.60, .92), P(.22, -.60, .92), .078 * e), .03 * e)
    f.quita(f.caja(P(0, -.51, 1.04), (.27 * e, .024 * e, .12 * e), .01 * e), .015 * e); f.une(f.esf(P(0, -.86, .78), (.22 * e, .14 * e, .16 * e)), .08 * e)  # labios y barbilla

def chacmool(r):
    f = Campo((-.98, -.02, -.5), (.98, 1.30, .5), r)
    for s in (-1, 1):
        z = s * .17
        f.une(f.cap((-.12, .27, z * 1.05), (-.50, .66, z * .95), .172, .138), .05)     # muslo
        f.une(f.cap((-.50, .66, z * .95), (-.66, .16, z), .126, .100), .035)          # pierna
        f.une(f.caja((-.74, .125, z), (.16, .055, .078), .03), .03)                   # pie
    f.une(f.cap((-.10, .27, 0), (.18, .36, 0), .20, .20, (1, .92, 1.25)), .07)         # vientre
    f.une(f.cap((.18, .36, 0), (.44, .56, 0), .20, .19, (1, 1, 1.35)), .09)            # pecho
    for s in (-1, 1):
        f.une(f.esf((.47, .60, s * .27), .118), .07)
        f.une(f.cap((.47, .58, s * .30), (.50, .19, s * .34), .095, .082), .04)      # brazo
        f.une(f.cap((.50, .19, s * .34), (.06, .47, s * .19), .080, .058), .03)      # antebrazo
        f.une(f.caja((.01, .515, s * .165), (.075, .036, .05), .025), .025)          # mano
        for k in range(3): f.surco(np.where(np.abs(f.x - .0) < .08, f.z - s * (.143 + .022 * k), 9) + np.where(np.abs(f.y - .55) < .05, 0, 9), .010, .0045)
        f.une(f.cap((-.595, .37, s * .163), (-.60, .33, s * .164), .108), .012); f.une(f.cap((-.645, .215, s * .17), (-.65, .19, s * .17), .098), .012)   # ajorcas
        f.une(f.cap((.30, .315, s * .266), (.265, .338, s * .254), .083), .010)      # pulsera
        f.une(f.caja((-.60, .165, s * .17), (.035, .075, .092), .02), .015)          # talonera de la sandalia
    f.une(f.cap((.47, .66, .0), (.50, .82, .02), .118, .105), .05)                    # cuello
    c = (.51, .955, .03); f.une(f.caja(c, (.135, .155, .135), .075), .03); rostro(f, (c[0], c[1] - .015, c[2] - .012), .152)
    f.une(f.caja((c[0], c[1] + .135, c[2] - .01), (.158, .052, .155), .022), .006)     # banda del tocado
    f.une(f.caja((c[0], c[1] + .195, c[2] - .015), (.140, .045, .138), .03), .008)
    f.surco(np.where((f.y > 1.05) & (f.y < 1.14), ((f.x - c[0] + .021) % .042) - .021, 9), .006, .004); f.surco(np.where(f.y > 1.0, f.y - 1.142, 9), .007, .005)
    for s in (-1, 1): f.une(f.caja((c[0] + s * .160, c[1] - .035, c[2] + .02), (.030, .105, .062), .012), .008); f.une(f.cil((c[0] + s * .160, c[1] - .03, c[2] + .082), 2, .024, .014), .006)   # orejeras
    f.une(f.caja((.375, .665, 0), (.022, .10, .15), .015, (0, 1, .60)), .012)           # pectoral
    f.une(f.cil((.03, .605, 0), 1, .152, .042, .012), .012); f.quita(f.cil((.03, .655, 0), 1, .108, .030, .012), .01)     # disco sobre el vientre
    f.une(f.caja((0, .045, 0), (.93, .05, .40), .012), .018)                           # base
    f.ruido(.16, .0045, 1); f.ruido(.05, .0022, 2); f.ruido(.016, .0011, 3); f.guarda("chacmool", 1.0)

def atlante(r):
    f = Campo((-.78, -.02, -.62), (.78, 4.72, .66), r)
    f.une(f.caja((0, .09, .04), (.56, .09, .50), .02), .01)                                                       # plinto
    for s in (-1, 1):
        x = s * .245
        f.une(f.caja((x, .27, .10), (.19, .10, .40), .04), .02)                                                 # pie
        f.une(f.cap((x, .38, 0), (x, 1.62, 0), .215, .240, (1, 1, 1.05)), .03)                                  # pierna
        f.une(f.caja((x, .47, .0), (.225, .14, .245), .05), .02)                                              # sandalia con serpiente
        for y in (.40, .47, .54): f.surco(np.where((f.y < .62), f.y - y, 9), .009, .007)
        for y in (1.02, 1.10, 1.18): f.une(f.cap((x, y, 0), (x, y + .001, 0), .250, .250, (1, .16, 1.05)), .012)   # rodilleras
        f.une(f.caja((x, 1.10, .245), (.07, .115, .035), .02), .01)
    f.une(f.caja((0, 1.0, -.10), (.36, .82, .16), .06), .06)                                                    # masa entre las piernas
    f.une(f.caja((0, 2.02, 0), (.52, .46, .36), .14), .06)                                                      # cadera
    f.une(f.caja((0, 2.85, 0), (.55, .60, .37), .17), .08)                                                      # torso
    t = np.maximum(np.abs(f.x) - .34 * np.clip((f.y - 1.32) / .62, 0, 1), np.maximum(f.y - 1.98, 1.30 - f.y)); f.une(np.maximum(t, np.abs(f.z - .36) - .055), .012)   # mandil triangular
    f.surco(np.where((f.z > .33) & (f.y < 1.98) & (f.y > 1.3), np.abs(f.x) - .26 * np.clip((f.y - 1.42) / .56, 0, 1), 9), .010, .008)
    f.une(f.caja((0, 2.10, 0), (.565, .115, .405), .06), .012); f.une(f.caja((0, 2.10, .40), (.13, .10, .05), .03), .01)      # cinturón y broche
    f.surco(np.where((f.y > 1.98) & (f.y < 2.22), np.abs(f.y - 2.10) - .075, 9), .010, .008)
    f.une(f.cil((0, 2.28, -.38), 2, .33, .075, .02), .012); f.quita(f.cil((0, 2.28, -.47), 2, .20, .03, .01), .01); f.une(f.cil((0, 2.28, -.44), 2, .10, .03, .01), .01)   # disco dorsal
    # pectoral en forma de mariposa
    X, Y = np.abs(f.x), f.y - 2.86; ala = np.minimum(np.maximum(X - (.17 + .27 * np.clip((Y + .02) / .26, 0, 1)), np.abs(Y - .13) - .145), np.maximum(X - (.15 + .20 * np.clip((-Y + .02) / .24, 0, 1)), np.abs(Y + .13) - .135))
    f.une(np.maximum(ala, np.abs(f.z - .385) - .055), .012); f.surco(np.where(f.z > .36, ala + .045, 9), .012, .008); f.une(f.cap((0, 2.62, .43), (0, 3.10, .43), .040), .01)
    for s in (-1, 1):
        f.une(f.cap((s * .60, 3.20, 0), (s * .625, 2.42, .02), .135, .115), .05)                                  # brazo
        f.une(f.cap((s * .625, 2.42, .02), (s * .60, 1.80, .10), .112, .100), .03); f.une(f.caja((s * .60, 1.68, .12), (.085, .115, .12), .04), .02)   # antebrazo y mano
        for y in (2.00, 2.06): f.une(f.cap((s * .608, y, .075), (s * .608, y + .001, .075), .125, .125, (1, .22, 1)), .008)
        f.une(f.cap((s * .60, 2.90, 0), (s * .60, 2.901, 0), .150, .150, (1, .30, 1)), .010)
    f.une(f.caja((-.60, 1.62, .27), (.035, .36, .035), .012), .008); f.une(f.cil((-.60, 1.62, .27), 0, .07, .04, .01), .008)     # lanzadardos
    for k in range(3): f.une(f.cap((.545 + .05 * k, 1.22, .24), (.545 + .05 * k, 2.02, .24), .020), .006)       # dardos
    f.une(f.cap((0, 3.36, 0), (0, 3.52, 0), .30, .29), .05); f.une(f.cap((-.24, 3.40, .22), (.24, 3.40, .22), .065), .02)
    c = (0, 3.72, .02); f.une(f.caja(c, (.315, .30, .30), .11), .04); rostro(f, (0, 3.755, .05), .33)
    for s in (-1, 1): f.une(f.caja((s * .385, 3.68, .02), (.055, .24, .155), .02), .01); f.surco(np.where(np.abs(f.x) > .39, np.abs(f.y - 3.68) - .17, 9), .01, .008)   # orejeras rectangulares
    f.une(f.caja((0, 4.05, 0), (.385, .085, .355), .05), .012)                                                  # banda frontal
    for k in range(-3, 4): f.une(f.cil((k * .105, 4.05, .355), 2, .040, .022, .008), .006)
    ang = np.arctan2(f.x, f.z); rad = np.hypot(f.x, f.z * 1.08); f.une(np.maximum(rad - (.385 + .05 * np.clip((f.y - 4.13) / .5, 0, 1)), np.abs(f.y - 4.38) - .25), .012)    # penacho
    f.surco(np.where(f.y > 4.15, (((ang + np.pi) % .1963) - .098) * .4, 9), .020, .011); f.surco(np.where(f.y > 4.12, f.y - 4.30, 9), .010, .008)
    for y in (1.27, 2.36, 3.31): f.surco(f.y - y, .016, .007)                                                   # juntas entre los cuatro bloques
    f.ruido(.4, .010, 4); f.ruido(.11, .0055, 5); f.ruido(.035, .0026, 6); f.guarda("atlante", 4.6)

if __name__ == "__main__":
    n = sys.argv[1]; globals()[n](float(sys.argv[2]) if len(sys.argv) > 2 else {"chacmool": .0075, "atlante": .013}[n])
