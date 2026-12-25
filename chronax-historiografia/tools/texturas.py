"""Texturas para las tomas de Blender y Three.js: tarjetas, páginas y hojas compuestas a partir de public/img.

Los textos de las páginas son los de la narración del reel (no simulan citas de ningún autor).
"""
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

R = Path(__file__).resolve().parent.parent
IMG = R / "public" / "img"
F = R / "blender" / "fuentes"
narr = " ".join(x["texto"] for x in json.loads((R / "tools" / "narracion.json").read_text()))


def fnt(n, t):
    return ImageFont.truetype(str(F / n), t)


def papel(w, h, base=(240, 224, 190), sem=1, som=(206, 172, 120)):
    rng = random.Random(sem)
    r = Image.effect_noise((w // 6, h // 6), 38).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    g = Image.effect_noise((w, h), 14)
    im = Image.new("RGB", (w, h), base)
    osc = Image.new("RGB", (w, h), som)
    im = Image.composite(osc, im, r.point(lambda v: max(0, min(255, int((v - 128) * 1.1 + 40)))))
    im = Image.composite(osc, im, g.point(lambda v: max(0, min(60, v - 118))))
    v = Image.new("L", (w, h), 0)
    ImageDraw.Draw(v).rectangle((w * .05, h * .04, w * .95, h * .96), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(w * .06))
    im = Image.composite(im, Image.new("RGB", (w, h), tuple(int(c * .86) for c in som)), v.point(lambda x: 120 + x * 135 // 255))
    for _ in range(26):
        x, y, a = rng.randrange(w), rng.randrange(h), rng.randrange(1, 5)
        ImageDraw.Draw(im).ellipse((x, y, x + a, y + a), fill=(170, 135, 90))
    return im


def parte(d, txt, f, ancho):
    out, lin = [], ""
    for p in txt.split():
        q = (lin + " " + p).strip()
        if d.textlength(q, f) > ancho:
            out.append(lin); lin = p
        else:
            lin = q
    return out + [lin]


def guarda(im, n, q=90):
    im.save(IMG / n, quality=q, optimize=True)


def pagina_texto():
    w, h = 1000, 1390
    im = papel(w, h, sem=3); d = ImageDraw.Draw(im)
    t = (44, 30, 20)
    d.text((w / 2, 150), "HISTORIA DE MÉXICO", font=fnt("CormorantGaramond-Bold.ttf", 60), fill=t, anchor="mm")
    d.line((w * .40, 208, w * .60, 208), fill=(110, 26, 23), width=3)
    f = fnt("CormorantGaramond-Medium.ttf", 33)
    y, k = 262, 0
    cuerpo = narr + " " + narr
    for lin in parte(d, cuerpo, f, 760):
        ps = lin.split()
        if len(ps) > 3:
            esp = (760 - sum(d.textlength(p, f) for p in ps)) / (len(ps) - 1)
            x = 120
            for p in ps:
                d.text((x, y), p, font=f, fill=t); x += d.textlength(p, f) + esp
        y += 40
        if y > h - 130:
            break
    guarda(im, "pagina_texto.jpg")


def mecanografiada():
    w, h = 1000, 1050
    im = papel(w, h, (242, 230, 202), 8); d = ImageDraw.Draw(im); rng = random.Random(5)
    f = fnt("IBMPlexMono-Regular.ttf", 27)
    y = 90
    for bloque, s in (("¿CÓMO HA CAMBIADO LA FORMA DE ESCRIBIR LA HISTORIA DE MÉXICO?", 24), (narr, 0)):
        for lin in parte(d, bloque, f, 800):
            x = 100
            for ch in lin:
                g = rng.randrange(20, 70)
                d.text((x, y + rng.uniform(-1.3, 1.3)), ch, font=f, fill=(g, g - 8, g - 14)); x += d.textlength("n", f)
            y += 44
            if y > h - 60:
                break
        y += s
    guarda(im, "hoja_mecanografiada.jpg")


FICHAS = {
    "gaos": ("GAOS, José (1900-1969)", ["El pensamiento hispanoamericano.", "México, El Colegio de México,", "1944."], "Filosofía / Historia de las ideas"),
    "miranda": ("MIRANDA, José (1903-1967)", ["El tributo indígena en la Nueva", "España durante el siglo XVI.", "México, El Colegio de México, 1952."], "Historia colonial / Instituciones"),
    "ogorman": ("O'GORMAN, Edmundo (1906-1995)", ["Crisis y porvenir de la ciencia", "histórica. México, Imprenta", "Universitaria, 1947."], "Teoría de la historia"),
    "zavala": ("ZAVALA, Silvio (1909-2014)", ["Las instituciones jurídicas en la", "conquista de América. Madrid,", "1935."], "Historia colonial / Instituciones"),
}


def ficha(k):
    """ficha bibliográfica mecanografiada (composición propia con datos bibliográficos reales)"""
    aut, obra, tema = FICHAS[k]
    w, h = 1250, 760
    im = papel(w, h, (246, 234, 206), 20 + len(aut), (222, 196, 150)); d = ImageDraw.Draw(im); rng = random.Random(len(aut))
    d.line((0, 150, w, 150), fill=(168, 52, 44), width=4)
    for y in range(230, h - 40, 80):
        d.line((0, y, w, y), fill=(150, 160, 160), width=2)

    def esc(x, y, t, f, c):
        for ch in t:
            d.text((x, y + rng.uniform(-1.4, 1.4)), ch, font=f, fill=c); x += d.textlength("n", f)
    f = fnt("IBMPlexMono-Regular.ttf", 52)
    esc(70, 74, aut, f, (34, 26, 20))
    g = fnt("IBMPlexMono-Regular.ttf", 48)
    for i, l in enumerate(obra):
        esc(120, 172 + 80 * i, l, g, (44, 34, 26))
    esc(70, 172 + 80 * 5, tema, fnt("IBMPlexMono-Regular.ttf", 42), (128, 34, 28))
    d.ellipse((w / 2 - 17, h - 62, w / 2 + 17, h - 28), fill=(70, 48, 30))
    guarda(im, f"ficha_{k}.jpg")


def recorte(n, w, h, cx=.5, cy=.5, z=1.0):
    im = Image.open(IMG / n).convert("RGB")
    W, H = im.size
    e = min(W / w, H / h) / z
    a, b = w * e, h * e
    x = min(max(cx * W - a / 2, 0), W - a); y = min(max(cy * H - b / 2, 0), H - b)
    return im.crop((round(x), round(y), round(x + a), round(y + b))).resize((w, h), Image.LANCZOS)


TARJ = {"mora": ("mora.jpg", .5, .30, 1.0), "alaman": ("alaman.jpg", .5, .30, 1.45), "sierra": ("sierra.jpg", .5, .36, 1.05),
        "juarez": ("juarez_1911.jpg", .52, .42, 1.35), "exilio": ("sinaia.jpg", .50, .5, 1.0), "m68": ("m68_60.jpg", .55, .5, 1.0)}
if __name__ == "__main__":
    pagina_texto(); mecanografiada()
    for k in FICHAS:
        ficha(k)
    for k, (n, cx, cy, z) in TARJ.items():
        if (IMG / n).exists():
            im = recorte(n, 590, 740, cx, cy, z)
            guarda(ImageOps.colorize(ImageOps.autocontrast(im.convert("L"), 1), (28, 18, 12), (244, 230, 200), mid=(142, 112, 78)), f"tarjeta_{k}.jpg")
        else:
            print("falta", n)
    if (IMG / "alaman_ms.jpg").exists():
        guarda(Image.open(IMG / "alaman_ms.jpg"), "doc_manuscrito.jpg")
    d = Image.open(IMG / "disturnell.jpg")
    W, H = d.size
    guarda(recorte("disturnell.jpg", 1000, 1390, .52, .70, 1.45), "disturnell_pagina.jpg")
    guarda(d.resize((1600, round(1600 * H / W)), Image.LANCZOS), "doc_disturnell.jpg")
    for a, b in (("tren_estacion", "mesa_tren"), ("catedral_1880s", "mesa_catedral"), ("zapata_1911", "mesa_zapata")):
        im = Image.open(IMG / f"{a}.jpg"); im.thumbnail((900, 900)); 
        guarda(ImageOps.colorize(im.convert("L"), (26, 17, 11), (242, 229, 202), mid=(138, 110, 78)), f"{b}.jpg")
