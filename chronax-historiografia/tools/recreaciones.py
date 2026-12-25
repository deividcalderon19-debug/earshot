"""Recreaciones gráficas del reel: portada de Mora, primeras planas y carteles de 1968, y materiales del corredor universitario.

Son composiciones nuevas, no facsímiles; en pantalla llevan la etiqueta «Recreación».
Textos documentados: los titulares son los de Excélsior y El Universal del 3 de octubre de 1968 y las demandas, las del pliego
petitorio del CNH (véase docs/fuentes.md). El cuerpo de las notas se deja como renglones sin texto para no atribuir palabras a nadie.
"""
import io
import random
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from texturas import fnt, papel

R = Path(__file__).resolve().parent.parent
D = R / "public" / "recreaciones"
D.mkdir(exist_ok=True)
_c = {}


def web(n, t):
    if n not in _c:
        f = TTFont(R / "public/fonts" / n); f.flavor = None; b = io.BytesIO(); f.save(b); _c[n] = b.getvalue()
    return ImageFont.truetype(io.BytesIO(_c[n]), t)


NEG, ROJ = (26, 20, 17), (132, 30, 24)


def palo(im, txt, cx, cy, ancho, alto, col=NEG):
    """letra de palo seco estirada hasta llenar un ancho y un alto, como en los carteles de linóleo"""
    f = web("inter-latin-700-normal.woff2", 200)
    x0, y0, x1, y1 = f.getbbox(txt)
    m = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0)
    ImageDraw.Draw(m).text((4 - x0, 4 - y0), txt, font=f, fill=255)
    m = m.resize((ancho, alto), Image.LANCZOS)
    im.paste(Image.new("RGB", m.size, col), (int(cx - ancho / 2), int(cy - alto / 2)), m)


def entinta(im, sem, k=0.5):
    """desgaste de tinta y grano de impresión"""
    r = np.random.default_rng(sem)
    a = np.asarray(im).astype(float)
    h, w = a.shape[:2]
    n = nd.gaussian_filter(r.normal(size=(h, w)), 0.8); n /= n.std()
    g = nd.zoom(nd.gaussian_filter(r.normal(size=(h // 8 + 1, w // 8 + 1)), 5), 8, order=1)[:h, :w]; g /= g.std()
    osc = 1 - a.mean(-1) / 255
    m = np.clip((n + g * .8 - 1.5) * k, 0, 1) * osc
    a += (np.array([222, 200, 160]) - a) * m[..., None]
    return Image.fromarray(np.clip(a + n[..., None] * 2.2, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.5))


def portada_mora():
    w, h = 980, 1560
    im = papel(w, h, (238, 222, 186), sem=21); d = ImageDraw.Draw(im)
    t = (42, 29, 20)
    B, M, I = "CormorantGaramond-Bold.ttf", "CormorantGaramond-Medium.ttf", "CormorantGaramond-SemiBoldItalic.ttf"
    c = lambda y, s, f, tam: d.text((w / 2, y), s, font=fnt(f, tam), fill=t, anchor="mm")
    c(300, "MÉJICO", B, 168); c(452, "Y SUS", M, 46); c(556, "REVOLUCIONES,", B, 104)
    d.line((w * .38, 660, w * .62, 660), fill=t, width=3)
    c(735, "OBRA ESCRITA", M, 46); c(798, "POR", M, 34); c(878, "JOSÉ MARÍA LUIS MORA", B, 60)
    d.line((w * .44, 975, w * .56, 975), fill=t, width=2)
    c(1215, "PARÍS,", B, 56); c(1290, "LIBRERÍA DE ROSA", M, 42); c(1375, "1836", B, 52)
    entinta(im, 1, .35).save(D / "portada_mora.jpg", quality=90)


def renglones(d, x, y, w, h, sem, col=(70, 60, 52)):
    r = random.Random(sem)
    while y < h:
        k = 1 if r.random() > .16 else r.uniform(.3, .8)
        d.rectangle((x, y, x + w * k, y + 4), fill=col)
        y += 11 if k == 1 else 17


def plana(nombre, cab, fecha, tit, sub, sem):
    w, h = 1300, 1800
    im = papel(w, h, (226, 212, 182), sem=sem, som=(196, 168, 122)); d = ImageDraw.Draw(im)
    d.text((w / 2, 130), cab, font=fnt("CormorantGaramond-Bold.ttf", 176), fill=NEG, anchor="mm")
    d.line((70, 238, w - 70, 238), fill=NEG, width=4); d.line((70, 286, w - 70, 286), fill=NEG, width=2)
    d.text((w / 2, 262), fecha, font=fnt("CormorantGaramond-Medium.ttf", 32), fill=NEG, anchor="mm")
    y = 350
    for s, a in tit:
        palo(im, s, w / 2, y + a / 2, w - 150, a); y += a + 34
    if sub:
        d.text((w / 2, y + 26), sub, font=fnt("CormorantGaramond-Bold.ttf", 50), fill=NEG, anchor="mm"); y += 84
    d.line((70, y + 6, w - 70, y + 6), fill=NEG, width=2)
    y += 34
    # hueco de fotografía en tono plano, sin imagen: no se simula una foto
    d.rectangle((70 + 296, y, w - 70, y + 470), fill=(128, 116, 98))
    d.text(((70 + 296 + w - 70) / 2, y + 235), "[ fotografía ]", font=fnt("CormorantGaramond-SemiBoldItalic.ttf", 46), fill=(214, 200, 170), anchor="mm")
    for i in range(4):
        x = 70 + i * 296
        renglones(d, x, y if i == 0 else y + 500, 268, h - 70, sem * 10 + i)
    entinta(im, sem, .4).save(D / f"{nombre}.jpg", quality=88)


def cartel(n, fondo, sem, dibuja):
    w, h = 1000, 1400
    im = papel(w, h, fondo, sem=sem, som=tuple(int(c * .84) for c in fondo)); dibuja(im, ImageDraw.Draw(im), w, h)
    entinta(im, sem, .8).save(D / f"cartel_{n}.jpg", quality=88)


def c_rejas(im, d, w, h):
    d.rectangle((90, 90, w - 90, 850), fill=NEG)
    for i in range(6):
        x = 170 + i * 132
        d.rectangle((x - 17, 90, x + 17, 850), fill=(222, 206, 172))
    # dos manos esquemáticas que sujetan los barrotes
    for cx, s in ((302, 1), (698, -1)):
        for k in range(4):
            d.rounded_rectangle((cx - 78, 380 + k * 52, cx + 78, 424 + k * 52), 22, fill=ROJ)
        d.rounded_rectangle((cx - 64, 575, cx + 64, 850), 26, fill=ROJ)
    palo(im, "LIBERTAD", w / 2, 975, 820, 150, ROJ)
    palo(im, "A LOS PRESOS", w / 2, 1130, 820, 100); palo(im, "POLÍTICOS", w / 2, 1265, 820, 120)


def c_libros(im, d, w, h):
    palo(im, "LIBROS SÍ", w / 2, 210, 820, 190, ROJ)
    cx, y = w / 2, 640
    d.polygon([(cx, y - 170), (cx - 370, y - 250), (cx - 370, y + 190), (cx, y + 270)], fill=NEG)
    d.polygon([(cx, y - 170), (cx + 370, y - 250), (cx + 370, y + 190), (cx, y + 270)], fill=ROJ)
    for i in range(6):
        yy = y - 160 + i * 58
        d.line((cx - 320, yy - 14, cx - 40, yy + 46), fill=(222, 206, 172), width=9); d.line((cx + 40, yy + 46, cx + 320, yy - 14), fill=(222, 206, 172), width=9)
    palo(im, "BAYONETAS", w / 2, 1060, 820, 130); palo(im, "NO", w / 2, 1240, 380, 170)


def c_dialogo(im, d, w, h):
    d.rounded_rectangle((90, 130, w - 90, 760), 90, fill=ROJ); d.polygon([(300, 740), (520, 740), (250, 960)], fill=ROJ)
    palo(im, "DIÁLOGO", w / 2, 345, 660, 190, (232, 216, 182)); palo(im, "PÚBLICO", w / 2, 580, 660, 160, (232, 216, 182))
    palo(im, "1968", w / 2 + 130, 1130, 540, 300)


def pliego():
    w, h = 1000, 1400
    im = papel(w, h, (232, 220, 192), sem=77); d = ImageDraw.Draw(im)
    f = web("ibm-plex-mono-latin-500-normal.woff2", 35); g = web("ibm-plex-mono-latin-500-normal.woff2", 52)
    d.text((w / 2, 150), "PLIEGO PETITORIO", font=g, fill=NEG, anchor="mm"); d.text((w / 2, 215), "Consejo Nacional de Huelga, 1968", font=f, fill=NEG, anchor="mm")
    L = ["1. Libertad a los presos políticos.", "2. Destitución de los jefes", "   de la policía.", "3. Desaparición del cuerpo", "   de granaderos.", "4. Derogación de los artículos", "   145 y 145 bis del Código Penal.",
         "5. Indemnización a las familias", "   de los muertos y a los heridos.", "6. Deslinde de responsabilidades", "   de los funcionarios."]
    for i, s in enumerate(L):
        d.text((110, 340 + i * 78), s, font=f, fill=NEG)
    entinta(im, 78, .9).save(D / "pliego.jpg", quality=88)


def piedra(n, celdas, w, h, tono, junta, sem, rel):
    """muro de piedra volcánica: celdas irregulares con junta; color y normal que se repiten sin costura"""
    r = np.random.default_rng(sem)
    p = r.uniform(size=(celdas, 2))
    p = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    asp = w / h
    k = cKDTree(p * (asp, 1))
    X, Y = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
    on = lambda e, s: nd.gaussian_filter(np.random.default_rng(s).normal(size=(h, w)), e, mode="wrap")
    wx, wy = on(14, sem + 1), on(14, sem + 2)
    d, i = k.query(np.stack([(X + wx / wx.std() * .006) * asp, Y + wy / wy.std() * .006], -1), k=2)
    b = np.clip((d[..., 1] - d[..., 0]) / (0.55 / np.sqrt(celdas / asp)), 0, 1)
    b = np.clip(b * 3.2, 0, 1) ** .7
    base = np.random.default_rng(sem + 3).uniform(-1, 1, celdas)[i[..., 0] % celdas]
    f1, f2 = on(1.2, sem + 4), on(5, sem + 5); f1 /= f1.std(); f2 /= f2.std()
    c = np.array(tono) * (1 + .20 * base + .06 * f1 + .07 * f2)[..., None]
    c = np.array(junta) * (1 - b[..., None]) + c * b[..., None]
    Image.fromarray(np.clip(c * 255, 0, 255).astype("uint8")).save(R / "public/tex" / f"{n}-color.jpg", quality=88)
    z = (b + .05 * f1 * b + .10 * f2 * b + .12 * base * b) * rel
    dx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)); dy = (np.roll(z, -1, 0) - np.roll(z, 1, 0))
    v = np.stack([-dx, dy, np.ones_like(dx)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True)
    Image.fromarray(((v * .5 + .5) * 255).astype("uint8")).save(R / "public/tex" / f"{n}-normal.jpg", quality=90)


if __name__ == "__main__":
    portada_mora()
    plana("plana_excelsior", "EXCÉLSIOR", "México, D. F., jueves 3 de octubre de 1968", [("RECIO COMBATE AL DISPERSAR", 120), ("EL EJÉRCITO UN MITIN", 120), ("DE HUELGUISTAS", 130)], None, 31)
    plana("plana_universal", "EL UNIVERSAL", "México, D. F., jueves 3 de octubre de 1968", [("TLATELOLCO,", 200), ("CAMPO DE BATALLA", 190)], None, 32)
    cartel("presos", (226, 208, 168), 41, c_rejas)
    cartel("libros", (232, 216, 180), 42, c_libros)
    cartel("dialogo", (222, 202, 160), 43, c_dialogo)
    pliego()
    piedra("piedra", 190, 1400, 1400, (.33, .29, .25), (.55, .49, .41), 5, 2.2)
