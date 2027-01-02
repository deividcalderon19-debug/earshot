"""Rótulos, realces y medidas del reel, en tiempo de referencia. El ámbar solo señala; el resto de los textos va en crema."""
from functools import lru_cache
import numpy as np, cv2
import grafica as G
from grafica import AMBAR, CREMA, BARRO, W, H, suave, sale, visible
from proyeccion import camara, pinta, corta_altar, circulo, puntos
import geometria as E3

SUAVE = (226, 216, 196)


def plano_activo(t): return "planta" if t >= 26.66 else "grua"


def dibuja(im, t, M):
    for a, b, f in ((0, 7.4, s1), (6.9, 18.2, s2), (17.7, 33.0, s3), (32.4, 46.0, s4), (45.5, 59.4, s5), (58.8, 71.3, s6), (71.0, 87.2, s7), (86.5, 120, s8)):
        if a <= t < b: f(im, t, M)


def s1(im, t, M):
    G.escribe(im, "CHRONAX", 62, 226, "cg", 58, CREMA, suave((1.15 - t) / .5), 9, "i", .9)      # enlaza con la firma del último cuadro
    o = visible(t, 1.22, 3.72, .14, .25)
    if o > 0: G.revela(im, "GUACHIMONTONES", W / 2, 292, "cg", 97, (t - 1.20) / .42, CREMA, 1.5, o, .95); G.escribe(im, "JALISCO", W / 2, 414, "i6", 42, CREMA, o * suave((t - 1.36) / .25), 15, sombra=.95)
    o2 = visible(t, 1.55, 3.7, .2, .25)
    if o2 > 0: G.escribe(im, "Fotografía de 2017 · Tlatollotl, CC BY-SA 4.0", W / 2, 478, "i5", 23, SUAVE, o2, sombra=.9)
    G.ficha(im, t, 3.55, 7.2, "Figura de barro · Nayarit", "Detalle de una maqueta antigua")
    o = visible(t, 4.45, 7.05, .35, .25)
    if o > 0: G.escribe(im, "29 cm", 78, 1128, "cg", 140, CREMA, o, al="i"); G.escribe(im, "altura de toda la maqueta", 84, 1286, "i5", 33, SUAVE, o * suave((t - 4.75) / .3), al="i")


def s2(im, t, M):
    if t < 9.75:
        G.ficha(im, t, 7.25, 9.55, "Occidente de México", "Relieve real, altura multiplicada por 9")
        c = camara("mapa_a", t); p = {k: pinta(c, v)[0][0] for k, v in puntos("mapa_a").items()}; o = visible(t, 7.1, 9.55, .35, .25)
        G.escribe(im, "JALISCO", *p["Jalisco"], "i6", 46, CREMA, o, 10); G.escribe(im, "NAYARIT", *p["Nayarit"], "i6", 34, SUAVE, o * .9, 7); G.escribe(im, "Océano Pacífico", *p["Pacifico"], "ci", 44, (176, 206, 206), o * .85); G.llamada(im, *p["Teuchitlán"], "Teuchitlán", 1, t, 7.75, 9.6, 30, -230, 40)
    if 9.4 < t < 13.1:
        c = camara("mapa_b", t); p = {k: pinta(c, v)[0][0] for k, v in puntos("mapa_b").items()}
        G.llamada(im, *p["Teuchitlán"], "Teuchitlán", -1, t, 9.75, 13.05, 40, 120, 40, guia=CREMA); G.llamada(im, *p["Volcán de Tequila"], "Volcán de Tequila", 1, t, 10.0, 13.05, 20, -120, 40, guia=CREMA); G.llamada(im, *p["Guachimontones"], "Guachimontones", 1, t, 11.1, 13.05, 40, -95, 40)
        G.ficha(im, t, 9.6, 13.1, "Valles de Jalisco", "Relieve SRTM ×1.7 · imagen Copernicus Sentinel-2")
    G.ficha(im, t, 12.95, 17.95, "Círculo 2 desde la loma", "Fotografía de 2017 · Tlatollotl, CC BY-SA 4.0")
    o = visible(t, 13.45, 17.6, .4, .3)
    if o > 0: G.escribe(im, "Occidente de México", W / 2, 340, "cg", 92, CREMA, o, sombra=.95); G.escribe(im, "Tradición Teuchitlán", W / 2, 446, "ci", 78, CREMA, o * suave((t - 13.85) / .4), sombra=.95)


def _pin(M, t, P):
    """Proyección durante la grúa (cámara 3D) o sobre la planta (vista cenital escalada)."""
    P = np.atleast_2d(np.asarray(P, float))
    if plano_activo(t) == "grua": c = camara("grua", t); return pinta(c, P)[0], ~corta_altar(c, P)
    z, cx, cy = M.vista_planta(t); k = E3.ALTO_CENIT / (E3.ALTO_CENIT - P[:, 2]); return np.c_[cx + P[:, :2] @ E3.U * z * k, cy - P[:, :2] @ E3.V * z * k], np.ones(len(P), bool)


def realza(im, M, t, P, op, color=AMBAR, g=3.4, u=1.0, relleno=0.0):
    if op > .003: q, v = _pin(M, t, P); G.traza(im, q, color, g, op, u, v, relleno, False)


def plataforma(im, M, t, k, op, color=AMBAR, relleno=.42, g=3.4):
    if op <= .003: return
    c = np.array(E3.planta(k)); c[:, 2] = E3.P_ALTO; q, v = _pin(M, t, np.r_[c, c[:1]]); G.traza(im, q, color, g, op, 1, v, relleno * v.all())


def titulo_sitio(im, t, a, b):
    o = visible(t, a, b, .3, .3)
    if o > 0: G.escribe(im, "Círculo 2 · La Iguana", W / 2, 1244, "cg", 84, CREMA, o, sombra=1)


def s3(im, t, M):
    G.ficha(im, t, 17.8, 19.72, "Círculo 2, La Iguana", "Fotografía de 2015 · AlejandroLinaresGarcia, CC BY-SA 4.0"); G.ficha(im, t, 19.55, 33.6, "Reconstrucción digital 3D", "Medidas publicadas; detalles aproximados")
    if t < 19.6: return
    o = visible(t, 20.75, 22.95, .35, .35)
    if o > 0:
        u = suave((t - 20.75) / .9); realza(im, M, t, circulo(E3.R_ALTAR + .1, .1, 181), o, g=4); realza(im, M, t, circulo(E3.R_CIMA, E3.H_ALTAR, 91), o * u, g=3); q, _ = _pin(M, t, [(0, 0, E3.H_ALTAR)]); G.llamada(im, *q[0], "Altar central", 1, t, 20.95, 22.95, 50, -120, 42)
    o = visible(t, 22.85, 24.1, .3, .4)
    if o > 0:
        e, i = circulo(E3.R_PATIO, .05), circulo(E3.R_ALTAR + .1, .05); realza(im, M, t, e, o, g=4.5); realza(im, M, t, i, o * .7, g=2.4); a = pano_anillo(M, t, e, i); k = (a * .26 * o)[..., None]; im *= 1 - k; im += k * np.float32(AMBAR[::-1]) / 255; q, _ = _pin(M, t, [E3.rad(262, 27, 0, .1)]); G.llamada(im, *q[0], "Patio elevado", -1, t, 22.95, 24.25, 10, 130, 42)
    for k in range(1, 11):
        t0 = 23.85 + .30 * (k - 1); o = visible(t, t0, 27.6, .16, .4) * (.55 + .45 * (1 - suave((t - t0 - .25) / .3)))
        if o > 0:
            plataforma(im, M, t, k, o, relleno=.52); c = np.array(E3.planta(k)).mean(0); c[2] = E3.P_ALTO; q, _ = _pin(M, t, [c]); G.escribe(im, str(k), q[0, 0], q[0, 1] - 30, "i7", 46, (20, 16, 10), o * suave((t - t0) / .12), sombra=0)
    o = visible(t, 24.1, 27.5, .25, .3)
    if o > 0: n = min(10, 1 + int(max(t - 23.85, 0) / .30)); G.etiqueta(im, W / 2, 368, f"{n} plataformas" if n > 1 else "1 plataforma", o, 50)
    o = visible(t, 27.45, 32.7, .5, .4)
    if o > 0: realza(im, M, t, circulo(E3.R_TOTAL, .1, 241, 234, 594), o, CREMA, 3.6, suave((t - 27.45) / 1.0))
    o = visible(t, 28.45, 30.35, .35, .25)
    if o > 0: G.escribe(im, "Guachimontón", W / 2, 1226, "cg", 84, CREMA, o, sombra=1); G.escribe(im, "altar, patio y plataformas", W / 2, 1322, "i5", 33, SUAVE, o, sombra=1)
    titulo_sitio(im, t, 30.5, 32.75)


def pano_anillo(M, t, e, i):
    m = np.zeros((H, W), np.uint8)
    for P, v in ((e, 255), (i, 0)): cv2.fillPoly(m, [np.int32(np.round(_pin(M, t, P)[0] * 16))], v, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def cota(im, p, q, op, u, color=CREMA, g=4):
    """Línea de medida con topes."""
    p, q = np.float32(p), np.float32(q); d = (q - p) / np.linalg.norm(q - p); n = np.float32([-d[1], d[0]]) * 15; r = p + (q - p) * u
    G.linea(im, p, r, color, g, op); G.linea(im, p - n, p + n, color, g, op); G.linea(im, r - n, r + n, color, g, op)


def s4(im, t, M):
    o = visible(t, 33.35, 42.35, .3, .35); z, cx, cy = M.vista_planta(t)
    if o > 0:
        f = 1 - .55 * suave((t - 36.1) / .5); u = suave((t - 33.4) / 1.1); cota(im, (cx - 57.5 * z, cy), (cx + 57.5 * z, cy), o * f, max(u, .01)); G.etiqueta(im, cx, cy - 46, "115 m", o * f * suave((t - 33.9) / .3), 48)
    G.ficha(im, t, 33.55, 42.25, "Reconstrucción digital 3D", "Plano orientado con el eje del juego de pelota")
    o = visible(t, 36.15, 39.3, .25, .5)
    if o > 0:
        u = suave((t - 36.15) / 2.55); az = 232 + 218 * u; P = circulo(E3.R_TOTAL, .1, max(3, int(3 + 180 * u)), 232, az); realza(im, M, t, P, o, AMBAR, 5); q, _ = _pin(M, t, [P[-1]]); G.punto(im, *q[0], 12, AMBAR, o, 24)
    for k, t0 in zip(E3.COMPARTIDAS, (39.20, 39.55, 39.90)): plataforma(im, M, t, k, visible(t, t0, 42.3, .2, .3), relleno=.62, g=4)
    o = visible(t, 40.35, 42.25, .3, .25)
    if o > 0: G.etiqueta(im, cx, cy - 23.5 * z, "3 plataformas compartidas", o, 40)
    o = visible(t, 41.25, 42.35, .3, .3)
    if o > 0: q = _pin(M, t, [E3.uv(a, b) for a, b in ((-61.5, 47.2), (49.5, 47.2), (49.5, 72.8), (-61.5, 72.8), (-61.5, 47.2))])[0]; G.traza(im, q, CREMA, 3.4, o, suave((t - 41.25) / .6)); G.etiqueta(im, q[:4, 0].mean(), q[2, 1] - 46, "Juego de Pelota 1", o, 42)
    compara_medidas(im, t, M)


def compara_medidas(im, t, M):
    """Panorámica real de la cancha en una franja y, debajo, las dos longitudes a la misma escala desde un origen común."""
    o = visible(t, 42.05, 47, .4, .1)
    if o <= 0: return
    im *= 1 - .86 * o; b = cv2.GaussianBlur(cv2.resize(im, (270, 480)), (0, 0), 5 * o + .1); im *= 1 - o; im += cv2.resize(b, (W, H)) * o; alto, y0 = 480, 372; u = (t - 42.0) / 3.7; d = sale((t - 42.1) / .6)
    f = M.foto("pelota", .615 - .10 * u, .5, alto / H, W / 2, alto / 2, W, alto); x = int((1 - d) * 160); im[y0:y0 + alto, x:] = im[y0:y0 + alto, x:] * (1 - d * o) + f[:, :W - x] * d * o
    G.ficha(im, t, 42.15, 60, "Juego de Pelota 1", "Fotografía de 2019 · Tlatollotl, CC BY-SA 4.0"); x0, e = 96, 7.35; y1, y2 = 1010, 1214; a = suave((t - 42.35) / 1.15); k = o * suave((t - 42.3) / .3)
    G.linea(im, (x0, y1 - 46), (x0, y2 + 46), CREMA, 2, k * .7)
    for y, m, tx, sub, c in ((y1, 115, "115 m", "La Iguana, de lado a lado", CREMA), (y2, 111, "111 m", "Juego de Pelota 1, con sus extremos", CREMA)):
        L = m * e * a
        if L > 2: cv2.rectangle(im, (x0, y - 13), (int(x0 + L), y + 13), tuple(float(v) / 255 * k + .03 * (1 - k) for v in ((204, 112, 72) if m == 115 else (150, 168, 104))[::-1]), -1)
        G.escribe(im, tx, x0 + 4, y - 88, "cg", 66, CREMA, k, al="i"); G.escribe(im, sub, x0 + 12 + G.ancho(tx, "cg", 66) + 18, y - 62, "i5", 32, SUAVE, k, al="i")
    v = visible(t, 43.55, 47, .3, .1); xa, xb = x0 + 111 * e, x0 + 115 * e; G.linea(im, (xa, y1 + 13), (xa, y2 + 46), AMBAR, 2.4, v); G.linea(im, (xb, y1 + 13), (xb, y2 + 46), AMBAR, 2.4, v); G.etiqueta(im, (xa + xb) / 2 - 18, y2 + 76, "4 m", v, 36, AMBAR)
    v = visible(t, 44.0, 47, .3, .1); xi = x0 + 10.5 * e; G.linea(im, (xi, y2 + 42), (xi + 90 * e, y2 + 42), CREMA, 2.6, v * .9); G.escribe(im, "espacio interior de juego: unos 90 m", xi + 4, y2 + 54, "i5", 30, SUAVE, v, al="i")


@lru_cache(1)
def pasos():
    """Segundo en que se enciende cada escalón: los 13 primeros, un cuarto de segundo antes de que la cámara los alcance; los 4 últimos, con la voz."""
    E = E3.escalones(); T = []
    for k in range(13):
        for t in np.arange(45.6, 48.7, 1 / 60):
            c = camara("ascenso", t); az = np.degrees(np.arctan2(c[0][0], c[0][1])); q, d = pinta(c, circulo(E[k][0], E[k][1], 1, az, az))
            if d[0] < .25 or not q[0, 1] < 1200: break
        T.append(t - .25)
    return [45.80, 46.12, 46.42, 46.66] + T[4:] + [49.74, 49.92, 50.10, 50.30]      # los cuatro primeros salen pronto de cuadro: se reparten a mano


def s5(im, t, M):
    G.ficha(im, t, 45.75, 52.72, "Reconstrucción digital 3D", "Altar central de La Iguana")
    if t < 52.7:
        c = camara("ascenso", t); E = E3.escalones(); T = pasos()
        for k in range(17):
            o = visible(t, T[k], T[k] + .85, .09, .45)
            if o > 0: P = circulo(E[k][0] + .18, E[k][1] + E3.HE * E3.BORD, 1441, 20, 380); q, d = pinta(c, P); v = (d > .25) & ~corta_altar(c, P + np.array([0, 0, .16])); G.traza(im, q, AMBAR, 5.5, o, 1, v)
        for i, j, b, tx in ((0, 13, 48.92, "escalones"), (13, 17, 51.4, "escalones más")):
            n = sum(t >= x for x in T[i:j]); o = visible(t, T[i], b, .12, .15); w = 84 + G.ancho(str(j - i), "cg", 190)
            if o > 0 and n: G.escribe(im, str(n), w, 320, "cg", 190, CREMA, o, al="d", sombra=.9); G.escribe(im, tx.replace("escalones", "escalón") if n == 1 else tx, w + 20, 436, "i6", 42, CREMA, o, al="i", sombra=.9)
        o = visible(t, 48.88, 49.76, .15, .12)
        if o > 0: G.escribe(im, "Descanso", 90, 350, "cg", 130, CREMA, o, al="i", sombra=.9); P = circulo(6.8, 7.70, 721, 20, 380); q, d = pinta(c, P); G.traza(im, q, AMBAR, 5.5, o, 1, (d > .25) & ~corta_altar(c, P + np.array([0, 0, .16])))
    G.ficha(im, t, 52.75, 59.1, "Esquema didáctico en 3D", "Corte del cuerpo superior del altar")
    if t > 53.3:
        c = camara("corte", t); h, p = pinta(c, [(0, 0, 9.72), (0, 0, 11.7)])[0]; G.llamada(im, *h, "Huella en la cima", -1, t, 53.55, 54.95, 40, -190, 42); o = visible(t, 55.15, 59.05, .25, .3)
        if o > 0:
            v = suave((t - 55.3) / .3) * o; G.linea(im, (p[0], p[1] - 110), (p[0], 452), AMBAR, 2.6, o, suave((t - 55.15) / .35)); G.punto(im, p[0], p[1] - 110, 7, AMBAR, o, 15); G.pega(im, G._pastilla(570, 124, 18), W / 2 - 285, 330, v * .78); G.escribe(im, "Hipótesis · Posible poste", W / 2, 345, "i6", 42, CREMA, v, sombra=0); G.escribe(im, "Silueta sin medidas comprobadas", W / 2, 403, "i5", 29, SUAVE, v, sombra=0)


NAY = ("Nayarit · Yale University Art Gallery · 1959.55.18", "Estilo Ixtlán del Río, 100 a. C.–250 d. C. · Fotografía: Yale")
def _pz(c, x, y): return W / 2 + (x - c[0]) * c[2], c[3] + (y - c[1]) * c[2]


def s6(im, t, M):
    G.ficha(im, t, 58.95, 71.3, *NAY); c = M.cam6(t); o = visible(t, 59.35, 62.75, .35, .25)
    if o > 0: ya, yb, x = _pz(c, 0, 829)[1], _pz(c, 0, 3243)[1], 128; u = suave((t - 59.35) / .9); cota(im, (x, yb), (x, ya), o, max(u, .01)); [G.linea(im, (x, yb + (ya - yb) * i / 29), (x + (14 if i % 5 else 24), yb + (ya - yb) * i / 29), CREMA, 2, o * .8) for i in range(30) if i / 29 <= u]; G.escribe(im, "29 cm", x + 46, ya + 62, "cg", 104, CREMA, o * u, al="i"); G.escribe(im, "alto total", x + 50, ya + 176, "i5", 30, SUAVE, o * u, al="i")
    G.llamada(im, *_pz(c, 1560, 1760), "Casa", -1, t, 63.25, 65.95, 30, -48, 42); G.llamada(im, *_pz(c, 2130, 2230), "Casa", 1, t, 63.55, 65.95, 10, -190, 42); G.llamada(im, *_pz(c, 1690, 2022), "Empieza a trepar", 1, t, 66.85, 68.75, 60, -170, 42); G.llamada(im, *_pz(c, 1640, 1290), "Ya está en la punta", -1, t, 69.75, 71.15, 10, -250, 42)


def s7(im, t, M):
    G.ficha(im, t, 71.15, 73.45, *NAY)
    if 73.3 < t < 78.7:
        o = visible(t, 73.45, 78.5, .4, .3); G.linea(im, (540, 120), (540, 1385), CREMA, 2.2, o * .9, suave((t - 73.9) / 1.3))
        G.escribe(im, "NAYARIT", 62, 178, "i7", 40, CREMA, o, 7, "i", .9); G.escribe(im, "Maqueta: 29 cm", 62, 232, "i5", 28, SUAVE, o, al="i", sombra=.9); G.escribe(im, "Yale 1959.55.18", 62, 270, "i5", 24, SUAVE, o * .9, al="i", sombra=.9)
        q = o * suave((t - 74.3) / .4); G.escribe(im, "JALISCO", 62, 852, "i7", 40, CREMA, q, 7, "i", .9); G.escribe(im, "Altar de La Iguana: 10 m", 62, 906, "i5", 28, SUAVE, q, al="i", sombra=.9); G.escribe(im, "Foto: Tlatollotl, CC BY-SA 4.0", 62, 944, "i5", 24, SUAVE, q * .9, al="i", sombra=.9); G.etiqueta(im, 790, 800, "Dos escalas distintas", o * suave((t - 75.2) / .4), 30)
    G.ficha(im, t, 78.4, 86.9, *NAY); o = visible(t, 81.45, 84.3, .3, .3)
    if o > 0: c = M.cam7(t); x, y = _pz(c, 1795, 1402); s = c[2]; a = np.radians(np.linspace(-198, 18, 50)); G.traza(im, np.c_[x + np.cos(a) * 108 * s, y - np.sin(a) * 26 * s], AMBAR, 3.2, o, suave((t - 81.45) / .5)); G.llamada(im, x + 108 * s * .95, y + 8 * s, "Punto de apoyo", 1, t, 81.75, 84.3, 20, 150, 42)


def s8(im, t, M):
    G.ficha(im, t, 86.75, 91.0, "Círculo 2 y campos de cultivo", "Fotografía de 2017 · Tlatollotl, CC BY-SA 4.0"); o = visible(t, 87.3, 90.75, .4, .3)
    if o > 0: G.escribe(im, "Otra hipótesis", W / 2, 330, "cg", 92, CREMA, o, sombra=.95); G.escribe(im, "Ceremonia de la cosecha del maíz", W / 2, 438, "ci", 62, CREMA, o * suave((t - 87.8) / .4), sombra=.95)
    G.ficha(im, t, 90.95, 94.45, "Reconstrucción digital 3D", "Vista desde el patio, a 1.60 m del suelo"); o = visible(t, 92.7, 95.9, .7, .7) * .62
    if o > 0:
        if t < 94.45: c = camara("patio", t); z0 = next((z for z in np.arange(9.9, 12, .05) if not corta_altar(c, [(0, 0, z)])[0]), 12); p, q = pinta(c, [(0, 0, z0), (0, 0, z0 + 4)])[0]      # solo lo que asoma sobre la cima
        else: p, q = np.array([W / 2 + (M.PANO_CX - M.va(94.1, 96.5, (M.PANO_CX - .016,), (M.PANO_CX,), t)[0]) * M.carga("pano").shape[1] * H / M.carga("pano").shape[0], M.PANO_CY * H]), None; q = p - (0, 330)
        for k in range(14): u = k / 14; G.linea(im, p + (q - p) * u, p + (q - p) * (u + .042), CREMA, 5, o * (1 - u) ** 1.1)
        G.escribe(im, "Posible poste", p[0] + 26, p[1] - 120, "i5", 30, CREMA, o * 1.2, al="i", sombra=.9)
    G.ficha(im, t, 94.45, 96.4, "La Iguana", "Fotografía de 2019 · Tlatollotl, CC BY-SA 4.0"); o = suave((t - 96.55) / .45)
    if o > 0: G.escribe(im, "CHRONAX", 62, 226, "cg", 58, CREMA, o, 9, "i", .9)
