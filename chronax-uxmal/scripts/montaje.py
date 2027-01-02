"""Montaje del reel: compone cada cuadro (3D, fotografía, rótulos, subtítulos) y lo codifica con FFmpeg.

  python scripts/montaje.py                    reel completo -> entregables/uxmal_chronax.mp4
  python scripts/montaje.py --hoja 1.5,8,24    hoja de contacto con esos segundos (revisión)
"""
import argparse, json, math, os, subprocess, sys
from multiprocessing import Process
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafica as G
from grafica import ORO, HUESO, TURQ, TERRA, W, H, suave, visible
from fotos import foto, carga, DATOS
from interpola import cuadro, marca
from plan import TOMAS, FOTOS, TARJETAS, FPS, FIN, N

R = Path(__file__).resolve().parent.parent; TI = json.loads((R / "guion" / "tiempos.json").read_text()); cv2.setNumThreads(1)
PAL, SUBS = TI["palabras"], TI["subs"]
def dice(p, esc, k=0): return [x["ini"] for x in PAL if x["esc"] == esc and x["p"].strip("¿?.,:").lower() == p][k]


# ---------- planos ----------
def enc(f, t): u = (t - f[1]) / (f[2] - f[1]); u = u * .82 + .18 * suave(u); return [a + (b - a) * u for a, b in zip(f[4], f[5])]
def p3d(k, t): v = TOMAS[k]; return (t - v["ini"]) * FPS * v["vel"]
def m3d(k, t, m): return marca(k, p3d(k, t), m)
def xy_foto(f, t, x, y):
    cx, cy, al, *_ = enc(f, t); h, w = carga(f[0])[0].shape[:2]; e = al * h / H; cx = min(max(cx * w, e * W / 2 + 2), w - e * W / 2 - 2); cy = min(max(cy * h, e * H / 2 + 2), h - e * H / 2 - 2); return (x * w - cx) / e + W / 2, (y * h - cy) / e + H / 2


PL = sorted([(v["ini"], v["ini"] + v["n"] / FPS / v["vel"], v["fund"], "3d", k) for k, v in TOMAS.items()] + [(f[1], f[2], f[3], "foto", i) for i, f in enumerate(FOTOS)])
TRANS = {("foto", "adivino_a"): "barrido", ("3d", "monjas_oeste"): "barrido", ("foto", "monjas_b"): "barrido", ("foto", "chultun_f"): "baja"}
MOJADAS = {(0, "mascaron_torre"): lambda t: 1.0, (90.0, "mascaron_esquina"): lambda t: suave((t - 91.4) / 1.4), (94.5, "mascaron_oeste"): lambda t: 1.0}


def plano(p, t):
    """Imagen de un plano con los efectos que le pertenecen (lluvia, realces)."""
    if p[3] == "3d":
        k = p[4]; im = cuadro(k, p3d(k, t), TOMAS[k]["vel"] == 1).copy()
        if k in ("chultun_a", "chultun_b", "chultun_c", "chultun_f"): lluvia_chultun(im, k, t)
        if k[:3] in ("mon", "adi"): l = (im @ np.float32([.114, .587, .299]))[..., None]; im = np.clip((l + (im - l) * 1.14 - .5) * 1.10 + .515, 0, 1)
        if k == "gota": im = im ** 1.05 * np.float32([.98, .95, .93])                     # misma luz nublada que el mascarón
        return im
    f = FOTOS[p[4]]; im = foto(f[0], *enc(f, t)).copy(); w = MOJADAS.get((f[1], f[0]))
    if w and (w := w(t)) > 0: l = (im @ np.float32([.114, .587, .299]))[..., None]; im = im * (1 - w) + (l + (im - l) * .78) ** (1 + .06 * w) * np.float32([.90, .85, .82]) * w; G.lluvia(im, t, .95 * w)   # cielo cubierto y lluvia añadidos
    if f[0] == "monjas_oeste": realce_muro(im, f, t)
    return im


def lluvia_chultun(im, k, t):
    a = TOMAS[k]["ini"]; s = t - a
    if k == "chultun_a":
        M = None
        if s > 5.0:                                                        # en el corte, la lluvia solo cae por encima del terreno
            b = m3d(k, t, "captacion"); y = b[1] if b else 400; u = suave((s - 5.0) / 1.6); yy = np.arange(H, dtype=np.float32); M = np.clip((y + 30 - yy) / 60, 0, 1)[:, None] * u + (1 - u)
        G.lluvia(im, t, .55 + .15 * suave(s / 2), M)
    elif k in ("chultun_c", "chultun_f"):
        b = m3d(k, t, "captacion"); y = b[1] if b else 300; yy = np.arange(H, dtype=np.float32); u = suave((s - .2) / 1.0) if k == "chultun_f" else 1.0; G.lluvia(im, t, .6, np.clip((y + 30 - yy) / 60, 0, 1)[:, None] * u + (1 - u))


def realce_muro(im, f, t):
    """Separa los dos registros de la fachada Puuc: muro liso abajo, friso labrado arriba."""
    for y0, y1, ta, tb in ((.560, .722, dice("abajo", "s6") - .1, 77.45), (.322, .530, 76.75, 77.85)):
        o = visible(t, ta, tb, .4, .25)
        if o <= 0: continue
        _, a = xy_foto(f, t, .5, y0); _, b = xy_foto(f, t, .5, y1); yy = np.arange(H, dtype=np.float32); m = np.clip((yy - a) / 10, 0, 1) * np.clip((b - yy) / 10, 0, 1); im *= (1 - (1 - m[:, None, None]) * .42 * o * (1 if y0 > .5 else .0)); im += m[:, None, None] * o * np.float32([.02, .05, .08])
        u = suave((t - ta) / .7); G.linea(im, (40, a), (W - 40, a), ORO, 3, o, u); G.linea(im, (W - 40, b), (40, b), ORO, 3, o, u)


def imagen(t):
    act = [p for p in PL if p[0] <= t < p[1]]
    if not act: act = [min(PL, key=lambda p: abs(p[1] - t))]
    act = act[-2:]; b = act[-1]; im = plano(b, t)
    if len(act) == 2 and b[2] and t < b[0] + b[2]:
        # el fundido termina antes que el plano saliente
        a = act[0]; dur = min(b[2], a[1] - b[0]); u = min(1.0, (t - b[0]) / dur); ia = plano(a, t); ka = "foto" if a[3] == "foto" else "3d"; kb = b[4] if b[3] == "3d" else FOTOS[b[4]][0]; tr = TRANS.get((ka, kb))
        if tr == "barrido":                                                # del presente a la reconstrucción: una línea dorada recorre la imagen
            v = suave(u); x = (v * 1.16 - .08) * W; xx = np.arange(W, dtype=np.float32); m = np.clip((x - xx) / 26 + .5, 0, 1)[None, :, None]; im = ia * (1 - m) + im * m; im += np.exp(-((xx - x) / 7) ** 2)[None, :, None] * np.float32([.42, .72, .88]) * .9 + np.exp(-((xx - x) / 60) ** 2)[None, :, None] * np.float32([.10, .18, .24])
        elif tr == "baja":                                                 # la cámara desciende del friso al subsuelo
            d = int(round(suave(u) * H)); q = np.empty_like(im); q[:H - d] = ia[d:]; q[H - d:] = im[:d]; im = q
            vel = int(abs(6 * u * (1 - u)) * H / (dur * FPS) * .5); im = cv2.blur(im, (1, max(1, vel | 1))) if vel > 2 else im
        else: u = suave(u); im = ia * (1 - u) + im * u
    return im


def tarjeta(im, t, k, t0, t1, ce, al, x, y, an, alt):
    """Fotografía auténtica en recuadro, para comparar el esquema con un resto real."""
    o = visible(t, t0, t1, .4, .3)
    if o <= 0: return
    F, _ = carga(k); h, w = F.shape[:2]; z = 1 - .06 * (t - t0) / (t1 - t0); hh = al * h * z; ww = hh * an / alt; cx, cy = ce[0] * w, ce[1] * h; r = cv2.getRectSubPix(F, (int(ww), int(hh)), (cx, cy)); r = cv2.resize(r, (an, alt), interpolation=cv2.INTER_AREA); y = int(y + (1 - G.sale((t - t0) / .5)) * 26); x = int(x); q = 5
    s = np.zeros((H, W), np.float32); s[y - q + 10:y + alt + q + 58, x - q:x + an + q] = 1; s = cv2.GaussianBlur(s, (0, 0), 16)[..., None] * .5 * o; im *= 1 - s
    m = im[y - q:y + alt + q + 50, x - q:x + an + q]; n = np.empty_like(m); n[:] = np.float32([.055, .047, .04]); n[:3] = n[-3:] = np.float32(ORO[::-1]) / 255; n[:, :3] = n[:, -3:] = np.float32(ORO[::-1]) / 255; n[q:q + alt, q:q + an] = r; m *= 1 - o; m += n * o
    G.escribe(im, "Boca de un chultún en Xkipché", x + 12, y + alt + 2, "i6", 21, HUESO, o, al="i", sombra=0); G.escribe(im, credito(k), x + 12, y + alt + 27, "i5", 16, (222, 214, 196), o, al="i", sombra=0)


# ---------- rótulos ----------
def credito(k): d = DATOS[k]; return f"Foto: {d['autor'].replace(' from United Kingdom', '').replace('Eden, Janine and Jim from New York City', 'Eden, Janine and Jim')} · {d['licencia'].replace(' ca', '')}"


def titulo_lateral(im, t, t0, t1, arriba, abajo, y=330, tam=84, tr=8):
    o = visible(t, t0, t1, .3, .35)
    if o <= 0: return
    yy = np.arange(H, dtype=np.float32); k = np.clip((y + tam * 4.6 - yy) / (tam * 3.6), 0, 1) if y < 700 else np.clip((yy - y + tam * 1.9) / (tam * 2.6), 0, 1); im *= (1 - .30 * o * k * k * (3 - 2 * k))[:, None, None]
    u = (t - t0) / 1.1; G.revela(im, arriba, W / 2, y, "cg", tam, u, HUESO, tr, o, .85); v = suave((t - t0 - .45) / .5) * o; G.linea(im, (W / 2 - 60, y + tam * 1.32), (W / 2 + 60, y + tam * 1.32), ORO, 2.4, v, 1); G.escribe(im, abajo, W / 2, y + tam * 1.45, "ci", 54, HUESO, v, sombra=1.0)


def rotulos(im, t):
    for i, f in enumerate(FOTOS):
        if f[1] <= t < f[2] and f[0] != "gran_piramide": G.ficha(im, t, f[1], f[2], DATOS[f[0]]["rotulo"], credito(f[0]))
    # escena 1
    o = visible(t, .25, 3.25, .3, .35)
    if o > 0: k = np.clip((np.arange(H, dtype=np.float32) - 760) / 300, 0, 1)[:, None, None] * .42 * o; im *= 1 - k; G.revela(im, "UXMAL", W / 2, 915, "cg", 224, (t - .25) / .9, HUESO, 24, o, .9); G.escribe(im, "La ciudad que guardaba la lluvia", W / 2, 1172, "ci", 68, HUESO, o * suave((t - .95) / .5), sombra=1.0)
    G.ficha(im, t, 3.35, 6.45, "Animación 3D", "Gota de lluvia sobre piedra caliza")
    # escena 2: mapas
    if 6.5 <= t < 9.2:
        G.ficha(im, t, 6.5, 8.95, "Relieve de México", "Elevación exagerada 14 veces · Terrain Tiles, Natural Earth")
        for k, x, tam, a, b, c in (("mexico", "MÉXICO", 46, 6.75, 8.0, HUESO), ("golfo", "Golfo de México", 32, 6.9, 8.1, TURQ), ("yucatan", "YUCATÁN", 50, 7.45, 8.95, HUESO)):
            q = m3d("mapa_a", t, k); o = visible(t, a, b)
            if q and o > 0 and 60 < q[0] < W - 60: G.escribe(im, x, min(max(q[0], 170), W - 170), q[1] - tam * .7, "ci" if k == "golfo" else "cg", tam, c, o, 0 if k == "golfo" else 6)
    if 8.8 <= t < 13.1:
        G.ficha(im, t, 9.0, 12.9, "Región Puuc, sur de Yucatán", "Elevación exagerada 6 veces · Imagen: Copernicus Sentinel-2, 2024")
        o = visible(t, 9.55, 11.5); G.revela(im, "REGIÓN PUUC", W / 2, 400, "cg", 92, (t - 9.55) / .8, HUESO, 12, o) if o > 0 else None
        for k, a, b in (("Muna", 9.4, 11.2), ("Ticul", 9.5, 11.0), ("Santa Elena", 9.6, 11.2), ("Kabah", 9.7, 11.2)):
            q = m3d("mapa_b", t, k); o = visible(t, a, b)
            if q and o > 0 and 30 < q[0] < W - 30 and q[1] < 1390: G.punto(im, *q[:2], 5, HUESO, o * .9); r = q[0] > W * .72; G.escribe(im, k, q[0] + (-14 if r else 14), q[1] - 20, "i5", 27, (236, 230, 214), o * .95, al="d" if r else "i", sombra=.95)
        q = m3d("mapa_b", t, "sierrita"); o = visible(t, 9.9, 11.3)
        if q and o > 0 and q[0] < W - 120: G.escribe(im, "Sierrita de Ticul", min(q[0] + 60, W - 190), q[1] + 6, "ci", 40, (240, 206, 170), o, sombra=1.0)
        q = m3d("mapa_b", t, "Uxmal"); o = visible(t, 9.3, 12.95)
        if q and o > 0:
            for j in range(2): v = ((t - 9.3) / 1.5 + j * .5) % 1; G.punto(im, *q[:2], 2, ORO, o * (1 - v) * .8, 14 + 60 * v)
            G.punto(im, *q[:2], 9, ORO, o); G.escribe(im, "UXMAL", q[0], q[1] - 96, "cg", 62, ORO, o, 6, sombra=1.0)
    # escena 3: chultún
    a, b, c = (TOMAS[f"chultun_{k}"]["ini"] for k in "abc")
    for k, x, y in (("chultun_a", a + .3, b), ("chultun_b", b + .1, c), ("chultun_c", c + .1, c + 5.1)): G.ficha(im, t, x, y, "Esquema didáctico en 3D", "Chultún, cisterna subterránea · viviendas hipotéticas" if k == "chultun_a" and t < a + 6 else "Corte transversal de un chultún")
    def ll(tm, mk, tx, lado, t0, t1, **kw):
        q = m3d(tm, t, mk) if t0 <= t <= t1 else None
        if q: G.llamada(im, q[0], q[1], tx, lado, t, t0, t1, **kw)
    for k, t0, t1, ce, al, (x, y), (an, alt) in TARJETAS: tarjeta(im, t, k, t0, t1, ce, al, x, y, an, alt)
    bo = m3d("chultun_a", t, "boca") if a <= t < b else None
    if bo: G.llamada(im, bo[0] + 250, bo[1] - 215, "Superficie de captación", -1, t, dice("superficie", "s3") - .1, 24.7, dy=-225, largo=30)
    ll("chultun_a", "boca", "Boca", -1, dice("entra", "s3"), 25.8, dy=-150, largo=70)
    ll("chultun_a", "cuello", "Cuello", 1, dice("estrecha", "s3") + .15, 30.3, dy=-60, largo=110)
    ll("chultun_a", "camara", "Cámara subterránea", 1, dice("cisterna", "s3"), 30.3, dy=-110, largo=40)
    ll("chultun_b", "pared", "Roca caliza", -1, dice("roca", "s3") - .5, 33.4, dy=-470, largo=0, codo=-60)
    ll("chultun_b", "pared_d", "Recubrimiento de estuco", -1, dice("estuco", "s3") - .15, 36.9, dy=-130, largo=40)
    if c + .3 <= t < c + 4.6:
        q = m3d("chultun_c", t, "litros"); ag = m3d("chultun_c", t, "agua"); o = visible(t, c + .35, c + 4.2)
        if q is not None and ag: q = min(q, 35000); tx = f"{int(round(q / 100) * 100):,}".replace(",", " ") + " L"; G.escribe(im, tx, W / 2, min(max(ag[1] - 110, 420), 1250), "i7", 54, HUESO, o * (1 - suave((t - 40.0) / .3)), sombra=1.0)
    o = visible(t, dice("hasta", "s3") + .1, 42.55, .25, .35)
    if o > 0:
        u = (t - dice("hasta", "s3") - .1) / .8; yy = np.arange(H, dtype=np.float32); im *= (1 - .34 * o * np.exp(-((yy - 1040) / 250) ** 4))[:, None, None]
        G.escribe(im, "HASTA", W / 2, 870, "i7", 40, HUESO, o * suave(u * 2), 14); G.revela(im, "35 000", W / 2, 905, "i7", 168, u, HUESO, -2, o, .9); G.escribe(im, "LITROS DE AGUA", W / 2, 1122, "i7", 46, HUESO, o * suave(u * 2 - .6), 9)
    # escena 4: aguadas
    o = visible(t, dice("aguadas", "s4") - .1, 48.7, .3, .3)
    if o > 0: G.revela(im, "Aguadas", W / 2, 770, "ci", 140, (t - dice("aguadas", "s4") + .1) / .7, HUESO, 1.5, o, .95)
    # escena 5: Pirámide del Adivino
    titulo_lateral(im, t, dice("siglos", "s5") - .2, 57.6, "SIGLOS VIII–X", "construcción de los grandes edificios", 1150, 88, 10)
    a5, b5 = TOMAS["adivino_a"]["ini"], TOMAS["adivino_b"]["ini"]; G.ficha(im, t, a5 + .3, b5 + .05, "Reconstrucción 3D hipotética", "A partir de planos y fotografías de la pirámide"); G.ficha(im, t, b5 + .05, 67.55, "Reconstrucción 3D hipotética", "Según la sección documentada por HJPD · CC BY-SA 3.0")
    titulo_lateral(im, t, dice("pirámide", "s5") - .05, 67.4, "PIRÁMIDE DEL ADIVINO", "Cinco etapas constructivas", 330, 76, 6)
    o = visible(t, dice("base", "s5") - .1, b5 + .1, .3, .2)
    if o > 0:
        u = suave((t - dice("base", "s5") + .1) / .6); q = {k: m3d("adivino_a", t, k) for k in "nseo"}
        if all(q.values()):
            G.linea(im, q["n"][:2], q["s"][:2], HUESO, 2, o * .85, u); G.linea(im, q["o"][:2], q["e"][:2], HUESO, 2, o * .85, u); G.escribe(im, "69 m", q["s"][0] + 16, q["s"][1] - 92, "i7", 40, HUESO, o * u, al="i", sombra=1.0); G.escribe(im, "49 m", q["e"][0] - 10, q["e"][1] + 14, "i7", 40, HUESO, o * u, al="d", sombra=1.0)
    for k, x in (("I", .0), ("II", .75), ("III", 1.35), ("IV", 1.95), ("V", 2.55)):
        t0 = b5 + (x + .45) / 1.25; o = visible(t, t0, 67.45, .25, .2); q = m3d("adivino_b", t, k) if o > 0 else None
        if q: e = 1 + .5 * (1 - G.sale((t - t0) / .35)); G.punto(im, q[0], q[1], 34 * e, (28, 26, 24), o * .80, 37 * e); w = G.ancho(k, "cg", 44); G.escribe(im, k, q[0], q[1] - 29, "cg", 44, ORO, o, sombra=0)
    # escena 6: Monjas
    a6 = TOMAS["monjas_a"]["ini"]; G.ficha(im, t, a6 + .3, 74.2, "Reconstrucción 3D hipotética", "Cuadrángulo de las Monjas · planta y medidas publicadas")
    titulo_lateral(im, t, dice("cuadrángulo", "s6") - .1, 69.9, "CUADRÁNGULO", "de las Monjas", 330, 92, 9)
    for j, (k, tx) in enumerate((("norte", "Norte"), ("este", "Este"), ("sur", "Sur"), ("oeste", "Oeste"))):
        t0 = dice("cuatro", "s6") - .05 + j * .22; o = visible(t, t0, 71.0, .25, .3); q = m3d("monjas_a", t, k) if o > 0 else None
        if q and q[2] > 0 and 60 < q[0] < W - 60 and 300 < q[1] < 1400: G.punto(im, q[0], q[1], 8, ORO, o, 17); G.escribe(im, tx, q[0], q[1] - 66, "i6", 36, HUESO, o, sombra=1.0)
    f = next(x for x in FOTOS if x[0] == "monjas_oeste")
    for tx, su, yf, t0, t1 in (("Muro liso", "abajo", .492, dice("muro", "s6") - .1, 76.80), ("Friso labrado", "arriba", .268, 76.85, 77.85)):
        o = visible(t, t0, t1, .3, .2)
        if o > 0: _, y = xy_foto(f, t, .5, yf); G.escribe(im, tx, W / 2, y - 10, "cg", 78, HUESO, o, 3, sombra=1.0)
    G.ficha(im, t, TOMAS["monjas_b"]["ini"] + .3, dice("celosías", "s6") - .1, "Reconstrucción 3D del friso", "Esquema de grecas, celosías y mascarones del Puuc")
    for k, tx, t0, t1 in (("greca", "Greca", dice("grecas", "s6") - .1, 82.0), ("celosia", "Celosía", dice("celosías", "s6") - .1, 82.3), ("columnillas", "Columnillas", dice("celosías", "s6") + .45, 83.7), ("mascaron", "Mascarón", dice("mascarones", "s6") - .05, 84.2)):
        o = visible(t, t0, t1, .25, .25); q = m3d("monjas_b", t, k) if o > 0 else None
        if q and -60 < q[0] < W + 60: x = min(max(q[0], 150), W - 150); dy = 190 if k != "columnillas" else 110; G.linea(im, (q[0], q[1] - 6), (x, q[1] - dy + 62), ORO, 2.4, o, suave((t - t0) / .35)); G.punto(im, q[0], q[1], 7, ORO, o); G.escribe(im, tx, x, q[1] - dy, "cg", 62 if k != "columnillas" else 52, HUESO, o, 2, sombra=1.0)
    titulo_lateral(im, t, dice("reconocer", "s6") - .2, 86.95, "ESTILO PUUC", "mosaico de piedra sobre muro liso", 1150, 96, 12)
    # escena 7
    titulo_lateral(im, t, dice("chaac", "s7") - .1, 94.5, "CHAAC", "dios maya de la lluvia", 1130, 128, 18)
    G.ficha(im, t, TOMAS["chultun_f"]["ini"] + .3, 100.9, "Esquema didáctico en 3D", "Corte transversal de un chultún")
    o = suave((t - 100.95) / .8)
    if o > 0:
        im *= 1 - .60 * o; G.revela(im, "UXMAL", W / 2, 560, "cg", 210, (t - 101.15) / .8, HUESO, 24); G.escribe(im, "Arquitectura, paisaje y agua", W / 2, 806, "ci", 62, HUESO, suave((t - 101.7) / .5))
        v = suave((t - 102.25) / .5); G.sello(im, W / 2, 1060 + (1 - v) * 14, v, 190); G.revela(im, "CHRONAX", W / 2, 1180, "cg", 104, (t - 102.45) / .7, HUESO, 20); G.escribe(im, "HISTORIA Y ARQUEOLOGÍA DE MÉXICO", W / 2, 1330, "i5", 27, ORO, suave((t - 102.95) / .5), 5.5)


def compone(n):
    t = (n + .5) / FPS; im = imagen(t); G.sombra_sub(im, 1 - suave((t - 100.6) / .6)); rotulos(im, t); G.subtitulo(im, t, SUBS, PAL); im = G.acabado(im, n)
    k = min(1.0, (FIN - t) / .45); im *= suave(k) if k < 1 else 1.0; return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)


def tramo(a, b, sal):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-g", "30", "-threads", "1", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(sal)], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(compone(n).tobytes())
    p.stdin.close(); sys.exit(p.wait())


def main():
    q = argparse.ArgumentParser(); q.add_argument("--hoja"); q.add_argument("--salida", default=str(R / "render" / "hoja.jpg")); q.add_argument("--procesos", type=int, default=os.cpu_count()); q.add_argument("--desde", type=float, default=0); q.add_argument("--hasta", type=float, default=FIN); q.add_argument("--columnas", type=int, default=6); q.add_argument("--ancho", type=int, default=360); a = q.parse_args()
    if a.hoja:
        T = [float(x) for x in a.hoja.split(",")]; L = [cv2.resize(compone(int(x * FPS)), (a.ancho, a.ancho * 16 // 9), interpolation=cv2.INTER_AREA) for x in T]
        while len(L) % a.columnas and len(L) > a.columnas: L.append(np.zeros_like(L[0]))
        c = min(a.columnas, len(L)); cv2.imwrite(a.salida, np.vstack([np.hstack(L[i:i + c]) for i in range(0, len(L), c)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); return
    d = R / "render" / "tramos"; d.mkdir(parents=True, exist_ok=True); paso = 75; A, B = int(a.desde * FPS), int(round(a.hasta * FPS)); L = [(x, min(x + paso, N)) for x in range(0, N, paso) if x < B and x + paso > A]; viv = []
    for x, y in L:                                                        # tramos de 2,5 s en paralelo; permite rehacer solo una parte
        while len(viv) >= a.procesos: viv[0].join(); assert viv[0].exitcode == 0; viv.pop(0); print(f"tramo hasta {x/FPS:.1f} s", flush=True)
        p = Process(target=tramo, args=(x, y, d / f"{x:05d}.mp4")); p.start(); viv.append(p)
    for p in viv: p.join(); assert p.exitcode == 0
    F = [d / f"{x:05d}.mp4" for x in range(0, N, paso)]
    if not all(f.exists() for f in F): print("faltan tramos; no se une"); return
    (d / "lista.txt").write_text("".join(f"file '{f.name}'\n" for f in F)); E = R / "entregables"; E.mkdir(exist_ok=True)
    une(d, E / "uxmal_chronax.mp4")


def une(d, sal, tasa="6500k"):
    """Une los tramos con la mezcla en dos pasadas; con 6,5 Mb/s el archivo queda por debajo de 100 MB."""
    col = ["-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]; v = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-preset", "slow", "-b:v", tasa, "-maxrate", "12M", "-bufsize", "20M", "-g", "60", "-passlogfile", str(d / "pasada"), *col]
    ent = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(d / "lista.txt")]
    subprocess.run([*ent, "-map", "0:v", *v, "-pass", "1", "-an", "-f", "null", os.devnull], check=True)
    subprocess.run([*ent, "-i", str(R / "audio" / "pistas" / "mezcla.wav"), "-map", "0:v", "-map", "1:a", *v, "-pass", "2", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", str(FIN), "-metadata", "title=Uxmal. La ciudad que guardaba la lluvia", "-metadata", "artist=CHRONAX", "-metadata:s:a:0", "language=spa", str(sal)], check=True); print("listo")


if __name__ == "__main__": main()
