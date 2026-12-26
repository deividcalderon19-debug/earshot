"""Escribe CREDITOS.md y docs/registro.csv a partir de docs/_fotos.json y de las listas de abajo.   Uso: python3 tools/registro.py"""
import csv
import json
import pathlib
import re
import urllib.parse as U

R = pathlib.Path(__file__).resolve().parent.parent
F = json.loads((R / "docs/_fotos.json").read_text())
LIC = {"zero/1.0": ("CC0", "https://creativecommons.org/publicdomain/zero/1.0/"), "dominio público": ("dominio público", "")}
MAF, INF, TODD, SMVK, EC = "Museo Archivo de la Fotografía, Gobierno de la Ciudad de México", "Infrogmation («Family photos of Infrogmation»)", "Gary Todd", "Sigvald Linné, Världskulturmuseerna (SMVK)", "Ehécatl Cabrera"
E1, E2, E3, BN = "encuadre", "encuadre y relieve estimado", "dentro de una pantalla", "dentro de una pantalla, en blanco y negro"
# clave: (escena, qué se ve, fecha de la toma, autor, tratamiento)
FOTOS = {
    "porfirio1906": ("1 y 7", "Comitiva de Porfirio Díaz en Teotihuacan", "ca. 1905-1910", "autor desconocido; versión coloreada por Andrés de la O", BN),
    "xolalpan2": ("1 y 7", "Excavaciones en Xolalpan, Teotihuacan", "1932", SMVK, BN),
    "teo32a": ("1 y 9", "Excavaciones de Sigvald Linné en Teotihuacan", "1932", SMVK, BN),
    "zocalo60": ("1", "Zócalo y Palacio Nacional", "década de 1960", "Guadalupe el Tricolor", BN),
    "mna74": ("1 y 2", "Entrada del Museo Nacional de Antropología", "marzo de 1974", INF, BN),
    "tlaloc34": ("2 y 8", "Monolito de Coatlinchán en su lugar de origen", "1934", "Ola Apenes", E2),
    "tlaloc34b": ("2", "Bodil Christensen y Helga Larsen sobre el monolito de Coatlinchán", "1934", "Sigvald Linné", E2),
    "tlaloc74": ("2, 7, 8 y 9", "Monolito frente al Museo Nacional de Antropología", "marzo de 1974", INF, BN),
    "coatlinchan": ("7", "Iglesia de Coatlinchán, Estado de México", "2007", "Luis Enrique Cruz", BN),
    "coy78a": ("1, 3, 7, 8 y 9", "Excavación de la Coyolxauhqui", "28 de febrero de 1978", MAF, E2),
    "coy78b": ("3 y 7", "Excavación de la Coyolxauhqui", "28 de febrero de 1978", MAF, E2),
    "coy78c": ("3, 4 y 7", "Excavación de la Coyolxauhqui", "28 de febrero de 1978", MAF, E2),
    "coy78d": ("3, 5 y 7", "Limpieza de la Coyolxauhqui", "28 de febrero de 1978", MAF, E2),
    "matos14": ("3", "Eduardo Matos Moctezuma en la Feria del Libro del Zócalo", "18 de octubre de 2013", "Marla Cepeda, Secretaría de Cultura de la Ciudad de México", E2),
    "tmcatedral": ("3 y 5", "Templo Mayor y Catedral Metropolitana", "2012", TODD, E2),
    "teotihuacan": ("5 y 8", "Teotihuacan", "2020", "Burkhard Mücke", E2),
    "paquime": ("5", "Paquimé, Chihuahua", "2020 (fecha de la ficha)", "Levi bernardo", E2),
    "montealban": ("5", "Monte Albán, Oaxaca", "2022", "Nosferattus", E2),
    "tzintzuntzan": ("5", "Tzintzuntzan, Michoacán", "2015 (fecha de la ficha)", "Arian Zwegers", E2),
    "palenque": ("5", "Palenque, Chiapas", "31 de diciembre de 2013", "Anagoria", E2),
    "chichen": ("5, 7 y 8", "Chichén Itzá, Yucatán", "2011", "Mariordo (Mario Roberto Durán Ortiz)", E2),
    "tepantitla": ("5, 7 y 8", "Mural de Tepantitla, Museo Nacional de Antropología", "2019", "Juan Carlos Fonseca Mata", E3),
    "maqueta": ("5, 7 y 8", "Maqueta del recinto de Tenochtitlan, Museo Nacional de Antropología", "2012", TODD, E3),
    "catedralaerea2": ("5", "Centro Histórico y Catedral desde el aire", "2024", "ProtoplasmaKid", E3),
    "mercado": ("6 y 7", "Diorama del mercado de Tlatelolco, Museo Nacional de Antropología", "2012", TODD, E1),
    "nino": ("6", "Niño y Mictlantecuhtli, Museo del Templo Mayor", "2024", EC, E2),
    "reinaroja": ("7 y 8", "Tumba de la Reina Roja, Palenque", "31 de diciembre de 2013", "Anagoria", E3),
    "pueblos": ("7", "«Los pueblos que defienden la vida», Caravana por el Agua y la Vida", "2022", EC, E2),
    "trique": ("7", "Mujeres triquis en una manifestación, Oaxaca de Juárez", "2024 (fecha de la ficha)", "Curtismayfieldlives", E1),
    "tequio6": ("7", "Tequio para reconstruir un aula, San Juan Achiutla, Oaxaca", "2021", "Eduardo Ruiz Mondragón", E1),
}
CC0 = "CC0"
BY = "CC BY 4.0"
MODELOS = [  # escena, qué es, autor, título, id, licencia
    ("2", "Monolito conocido como Tláloc", "rmark", "Monolith of Tlaloc", "66d262a37818470790536b7bd9ef0ec4", BY),
    ("3 y 7", "Coyolxauhqui, Museo del Templo Mayor", "SBCVL_UCSF", "Coyolxauhqui Stone at Templo Mayor", "d86917e3901143faae478168d31d9e4c", BY),
    ("5", "Piedra del Sol, Museo Nacional de Antropología", "rmark", "Aztec Calendar Stone", "c5546bcb4b0447e3acf0031df9338ff5", BY),
    ("6", "Máscara teotihuacana", "Marisela González Q.", "Máscara teotihuacana", "11694883e2364cb3bf5299bebb2814e2", BY),
    ("6", "Chalchiuhtlicue", "Minneapolis Institute of Art", "Chalchiuhtlicue", "cc716337f8804046a55da0383820ba82", CC0),
    ("4 y 6", "Vasija maya, reproducción", "portunes", "Mayan Pot", "eebcf9f77cec4874a2de8eadcc70dd2c", BY),
    ("4", "Cucharilla de arqueólogo", "Opus Poly", "Archaeology Trowel", "46c6a91c78d1451bb3f9081543c31144", BY),
    ("1, 2, 7 y 8", "Televisor de cinescopio, base del aparato de los sesenta", "Virtual Museums of Małopolska", "Black and white “Belweder” OT 1782 TV set", "5c2be264f3ce4e11ac9387505e0bcea0", CC0),
    ("3, 4, 7 y 8", "Televisor de los setenta", "Tom Seddon", "Retro Television", "e938241a182a4229ad48a1fc589e676e", BY),
    ("4, 7 y 8", "Televisor de los noventa", "Warkarma", "1990 TV", "f4a523c95d964e1c973856c9b2bca233", BY),
    ("1", "Radio", "Discover", "Vintage Radio", "d7d924cb3d1f4b229e2aa62dcee77fd3", BY),
    ("1", "Sofá", "Tom Seddon", "Mid Century Modern Sofa", "1f9f52ae17d642b582d0c5ccf9dd64b3", BY),
    ("3", "Automóvil «vocho»", "aleksey.matveenko", "1963 Volkswagen Beetle", "f03e5ba5e81b4562958645fe27565f3a", BY),
    ("3", "Camioneta", "Batuhan13", "VW Bus 1971", "4e19f98e9e804a309ddd81e8b235ab88", BY),
    ("3", "Automóvil", "ROH3D", "Low Poly Car - Chrysler Saratoga 1960", "3fa89e6bf78b49aab111af4195efb6fe", BY),
    ("3", "Pila de periódicos", "karlwirbelwind", "[CC0] Newspaper Stack", "c4311a0b918643af97904e10c7a34efc", CC0),
]
URL_LIC = {CC0: "https://creativecommons.org/publicdomain/zero/1.0/", BY: "https://creativecommons.org/licenses/by/4.0/"}
MAPAS = [
    ("2", "Cuenca de México en relieve", "Terrain Tiles (Mapzen, AWS Open Data)", "https://registry.opendata.aws/terrain-tiles/", "Relieve exagerado; recorrido esquemático entre Coatlinchán y Chapultepec"),
    ("5", "Mapa de México en relieve", "Terrain Tiles (Mapzen, AWS Open Data)", "https://registry.opendata.aws/terrain-tiles/", "Relieve exagerado; siete sitios arqueológicos por coordenadas"),
]


def licencia(k):
    n = F[k]["licencia"][0]
    if n in LIC:
        return LIC[n]
    t, v = n.split("/")
    return f"CC {t.upper()} {v}", f"https://creativecommons.org/licenses/{n}/"


def enlace(t, u):
    return f"[{t}]({u})" if u else t


def ficha(k):
    return "https://commons.wikimedia.org/wiki/File:" + U.quote(F[k]["archivo"].replace(" ", "_"), safe=",'")


def main():
    usadas = {m for f in (R / "src").rglob("*.ts*") for m in re.findall(r'["/]([a-z]+\w*)(?:\.jpg)?"', f.read_text()) if m in F and (R / f"public/img/{m}.jpg").exists()}
    if usadas != set(FOTOS):
        raise SystemExit(f"El registro no coincide con las fotos usadas: sobran {set(FOTOS) - usadas}, faltan {usadas - set(FOTOS)}")
    en_modelos = {p.stem for p in (R / "public/modelos").glob("*.glb")}
    foto = [f"| {e} | {q}, {f} | {a} | {enlace(*licencia(k))} | {t} | [{F[k]['archivo'].replace('|', '-')}]({ficha(k)}) |" for k, (e, q, f, a, t) in FOTOS.items()]
    mod = [f"| {e} | {q} | {a} | {enlace(l, URL_LIC[l])} | [{t.replace('[', '(').replace(']', ')')}](https://sketchfab.com/3d-models/{u}) |" for e, q, a, t, u, l in MODELOS]
    plantilla = (R / "docs/_creditos.plantilla.md").read_text()
    (R / "CREDITOS.md").write_text(plantilla.replace("{{FOTOS}}", "\n".join(foto)).replace("{{MODELOS}}", "\n".join(mod)))
    with (R / "docs/registro.csv").open("w", newline="", encoding="utf-8-sig") as s:
        w = csv.writer(s)
        w.writerow(["tipo", "escena", "descripción", "fecha", "autor", "licencia", "enlace de la licencia", "tratamiento", "ficha de origen", "archivo en el proyecto"])
        for k, (e, q, f, a, t) in FOTOS.items():
            w.writerow(["fotografía", e, q, f, a, *licencia(k), t, ficha(k), f"public/img/{k}.jpg"])
        for e, q, a, t, u, l in MODELOS:
            w.writerow(["modelo 3D", e, f"{q} («{t}»)", "", a, l, URL_LIC[l], "malla simplificada", f"https://sketchfab.com/3d-models/{u}", "public/modelos"])
        for e, q, a, u, n in MAPAS:
            w.writerow(["mapa", e, q, "", a, "", "", n, u, "public/tex"])
    print(len(FOTOS), "fotografías,", len(MODELOS), "modelos,", len(MAPAS), "mapas; GLB en el proyecto:", len(en_modelos), sorted(en_modelos))


main()
