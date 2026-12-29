"""Escribe CREDITOS.md y docs/registro.csv a partir de docs/_fotos.json y de las listas de abajo.   Uso: python3 tools/registro.py"""
import csv
import json
import pathlib
import re
import urllib.parse as U

R = pathlib.Path(__file__).resolve().parent.parent
F = json.loads((R / "docs/_fotos.json").read_text())
E1, E2, E3, E4 = "encuadre", "encuadre y relieve estimado", "recorte de la figura", "encuadre, relieve estimado y textura del modelo 3D"
PK, OS = "ProtoplasmaKid", "Omar David Sandoval Sida"
# clave: (escena, qué se ve, fecha de la toma, autor, tratamiento)
FOTOS = {
    "aztnoche": ("1", "Estadio Azteca de noche, desde el aire", "13 de mayo de 2026", PK, E2),
    "aztnoche2": ("1", "Estadio Azteca de noche, desde el aire (fondo)", "13 de mayo de 2026", PK, E1),
    "mex1930": ("1", "Selección Mexicana antes de jugar contra Francia, Mundial de Uruguay", "13 de julio de 1930", "autor desconocido", E1),
    "mex1970": ("1", "México contra la Unión Soviética, Estadio Azteca", "31 de mayo de 1970", "autor desconocido; publicada en El Gráfico, núm. 2643", E2),
    "hugo86": ("1 y 6", "Hugo Sánchez con su hijo", "junio de 1986", "autor desconocido", E2),
    "bandera": ("1 y 7", "Celebración en el Ángel de la Independencia", "11 de junio de 2026", "Wotancito", E2),
    "tribuna": ("1 y 8", "Afición mexicana al terminar el partido inaugural del Mundial", "11 de junio de 2026", OS, E2),
    "jug_xoch": ("2", "Jugador de pelota, Xochipala, Guerrero. Walters Art Museum", "1200-900 a. C.", "Walters Art Museum", E3),
    "jug_colima": ("2", "Jugador de pelota con máscara, Comala, Colima", "200 a. C.-200 d. C.", "Daderot", E3),
    "jug_met": ("2", "Jugador de pelota. The Metropolitan Museum of Art", "siglo I a. C.-siglo III d. C.", "The Metropolitan Museum of Art", E3),
    "jug_lacma": ("2", "Jugador de pelota ataviado. LACMA", "550-850 d. C.", "Los Angeles County Museum of Art", E3),
    "chichen": ("2", "Gran Juego de Pelota, Chichén Itzá, Yucatán", "3 de enero de 2014", "Anagoria", E2),
    "tajin": ("2 y 7", "Juego de Pelota Sur, El Tajín, Veracruz", "30 de enero de 2010", "AlejandroLinaresGarcia", E2),
    "montealban": ("2", "Juego de pelota, Monte Albán, Oaxaca", "sin fecha en la ficha", "Andrew McMillan", E2),
    "tajinrel": ("2", "Tablero del Juego de Pelota Sur, El Tajín", "7 de marzo de 2007", "Simon Burchell", E2),
    "ulama1": ("2", "Jugador de ulama, Sinaloa", "30 de mayo de 2004", "MichaelBueker", E2),
    "ulama2": ("2", "Jugadores de ulama, Sinaloa", "30 de mayo de 2004", "MichaelBueker", E2),
    "j98": ("1, 3 y 7", "Camiseta de la Selección, Mundial de 1998. Exposición «Fútbol. Diseñando una pasión»", "26 de junio de 2026", PK, E4),
    "piedra": ("3", "Piedra del Sol, Museo Nacional de Antropología", "24 de diciembre de 2013", "Anagoria", E2),
    "q22b": ("3", "Argentina contra México, Mundial de Qatar", "26 de noviembre de 2022", "Hossein Zohrevand, Tasnim News Agency", E2),
    "q22c": ("3", "Argentina contra México, Mundial de Qatar", "26 de noviembre de 2022", "Hossein Zohrevand, Tasnim News Agency", E2),
    "q22d": ("3", "Camiseta de la Selección, Qatar 2022. Exposición «¿De qué color pinta el verde?», El Colegio Nacional", "25 de mayo de 2026", PK, E2),
    "q22j": ("3 y 7", "Camiseta de la Selección, Qatar 2022. Exposición «¿De qué color pinta el verde?», El Colegio Nacional", "25 de mayo de 2026", PK, E2),
    "j26": ("3 y 7", "Aficionado con la camiseta de 2026 tras el México-Ecuador", "30 de junio de 2026", "Wotancito", E4),
    "xstadio": ("4", "Estadio Caliente, Tijuana", "21 de febrero de 2020", "Chiko elektriko", E2),
    "xcorona": ("4", "Joe Corona con los Xolos", "13 de julio de 2012", "Hefebreo", E2),
    "xgalindo": ("4", "Gerardo Galindo con los Xolos", "11 de mayo de 2011", "Hefebreo", E2),
    "xolovivo": ("4", "Xoloitzcuintle", "4 de julio de 2021", "Canarian", E2),
    "bc": ("4", "Biblioteca Central de la UNAM desde el aire", "sin fecha en la ficha", "ficha a nombre de Juan O'Gorman, autor del mural", E2),
    "bc58": ("4", "Mural de la Biblioteca Central, detalle", "28 de diciembre de 2021", "Luis Alvaz", E4),
    "sosa": ("4", "Ismael Sosa, Pumas contra León", "10 de abril de 2016", "Los ruidos del deporte", E2),
    "fidel": ("4", "Fidel Martínez, Pumas contra León", "10 de abril de 2016", "Los ruidos del deporte", E2),
    "cortes": ("4", "Javier Cortés, Pumas contra León", "10 de abril de 2016", "Los ruidos del deporte", E2),
    "fuentes16": ("4", "Luis Fernando Fuentes, Pumas contra León", "10 de abril de 2016", "Los ruidos del deporte", E2),
    "ochoa": ("4", "Guillermo Ochoa", "mayo de 2013", "G.Garitan", "encuadre y recorte de la figura"),
    "malacates": ("4", "Malacates mexicas de cerámica", "4 de julio de 2012", "Gary Todd", E2),
    "mitla4": ("4", "Grecas de Mitla, Oaxaca", "24 de diciembre de 2017", "Leonardo Vazquez", E2),
    "mitlag": ("4 y 6", "Patio de las Grecas, Mitla", "26 de diciembre de 2009", "Thelmadatter", E2),
    "azt86": ("5 y 6", "Estadio Azteca durante el Mundial de 1986", "1986", "Karl Oppolzer", E2),
    "cer86": ("5", "Ceremonia inaugural del Mundial de 1986", "31 de mayo de 1986", "autor desconocido; publicada en El Gráfico", E2),
    "placa": ("5", "Placa de la obra del Estadio Azteca", "16 de mayo de 2022", "Luicheto", E2),
    "cu": ("5", "Estadio Olímpico Universitario desde el aire", "14 de mayo de 2026", PK, E2),
    "cu11": ("5", "Estadio Olímpico Universitario desde el aire", "14 de mayo de 2026", PK, E2),
    "rivera7": ("5", "Mural de Diego Rivera, Estadio Olímpico Universitario", "16 de enero de 2025", "Luisalvaz", E2),
    "rivera8": ("5", "Mural de Diego Rivera, cabeza de la serpiente", "16 de enero de 2025", "Luisalvaz", E2),
    "hule": ("6", "Pelota de hule mexica, Museo Nacional de Antropología", "4 de julio de 2012", "Gary Todd", E2),
    "azt_ball": ("6", "Balón Azteca, 1986 (fuente de la textura del modelo)", "9 de diciembre de 2009", "Shine 2010", "textura del modelo 3D"),
    "azt_ball4": ("6", "Balón Azteca. Exposición «Fútbol. Diseñando una pasión»", "26 de junio de 2026", PK, E2),
    "anillo": ("6", "Anillo del Gran Juego de Pelota, Chichén Itzá", "junio de 1994", "HJPD", "textura del modelo 3D"),
    "anillo2": ("6", "Anillo del Gran Juego de Pelota, Chichén Itzá", "27 de noviembre de 2002", "Kåre Thor Olsen", E2),
    "angel12": ("7", "Celebración en el Ángel de la Independencia (fondo)", "11 de junio de 2026", PK, E1),
    "j1953": ("7", "Camiseta de José Luis Lamadrid. Exposición «¿De qué color pinta el verde?», El Colegio Nacional", "25 de mayo de 2026", PK, E2),
    "j80": ("7", "Camiseta de la Selección, Adidas. Exposición «Fútbol. Diseñando una pasión»", "26 de junio de 2026", PK, E2),
    "paquime": ("7", "Paquimé, Chihuahua", "15 de marzo de 2020", "Levi bernardo", E1),
    "tzintzuntzan": ("7", "Tzintzuntzan, Michoacán", "5 de abril de 2015", "Arian Zwegers", E1),
}
CC0, BY = "CC0", "CC BY 4.0"
MODELOS = [  # escena, qué es, autor, título, id, licencia
    ("1, 3, 4, 7 y 8", "Piedra del Sol, Museo Nacional de Antropología", "rmark", "Aztec Calendar Stone", "c5546bcb4b0447e3acf0031df9338ff5", BY),
    ("1, 3, 4 y 7", "Camiseta: malla base de todas las prendas; se retiró el diseño original y se cambió la textura", "Carlos.Maciel", "Football Shirt FC Barcelona", "a003899747f340fa81cd7146488bca0e", BY),
    ("3", "Relieve de Tula, Hidalgo", "Jorge Cu", "Quetzalcoatl - Tula Hidalgo", "1b3fe2643876448e940feb4b1257edfb", BY),
    ("4 y 7", "Perro de Colima", "Minneapolis Institute of Art", "Colima Dog, circa 100 - 300 CE", "c401f8de8bdf4795bfc46fbee04a36fc", CC0),
    ("4", "Mictlantecuhtli, Museo Británico", "SDCELAR - British Museum", "Figure of Mictlantecuhtli - British Museum", "e02362472a8f440fa1c5366a509f94ba", BY),
    ("4", "Vaciado de una escultura mexica", "Världskulturmuseerna", "Copy of Aztec god (Quetzalcoatl or Xolotl?)", "4640a165d390486d9f42332cad2d1365", BY),
    ("7", "Cabeza olmeca", "carrollths", "Olmec Head", "a9ec7d1b19374447869b97a3362e4ee1", BY),
    ("7", "Urna zapoteca", "Bonn Center for Digital Humanities", "Zapotec ceramic vessel", "db9bc2c169934ef3868c3013c6f9f03b", BY),
    ("7", "Figura femenina de Nayarit", "unhvrc", "Nayarit Ceramic Female Figure", "d8b3f5753116491dac9ec4d9fc205da7", BY),
    ("7", "Escultura huasteca", "zlonka", "Huastec Statue", "89c7aac7e6604bae89cb1d6940ccfd2d", BY),
    ("7", "Vasija maya, reproducción", "portunes", "Mayan Pot", "eebcf9f77cec4874a2de8eadcc70dd2c", BY),
]
URL_LIC = {CC0: "https://creativecommons.org/publicdomain/zero/1.0/", BY: "https://creativecommons.org/licenses/by/4.0/"}
MAPAS = [("7", "Mapa de México en relieve", "Terrain Tiles (Mapzen, AWS Open Data)", "https://registry.opendata.aws/terrain-tiles/", "Relieve exagerado; seis regiones aproximadas y ocho sitios por coordenadas")]


def licencia(k):
    n = F[k]["lic"]
    return ("dominio público", "") if n == "Public domain" else (n, F[k]["lu"] or URL_LIC.get(n, ""))


def enlace(t, u):
    return f"[{t}]({u})" if u else t


def ficha(k):
    return "https://commons.wikimedia.org/wiki/File:" + U.quote(F[k]["t"].replace(" ", "_"), safe=",'")


def main():
    usadas = {p.stem for p in (R / "public/img").iterdir() if not p.stem.endswith("_h")} | {"azt_ball"}      # el balón se proyecta en public/tex
    if usadas != set(FOTOS):
        raise SystemExit(f"El registro no coincide con las fotos usadas: sobran {set(FOTOS) - usadas}, faltan {usadas - set(FOTOS)}")
    en_modelos = {p.stem for p in (R / "public/modelos").glob("*.glb")}
    foto = [f"| {e} | {q}, {f} | {a} | {enlace(*licencia(k))} | {t} | [{F[k]['t'].replace('|', '-')}]({ficha(k)}) |" for k, (e, q, f, a, t) in FOTOS.items()]
    mod = [f"| {e} | {q} | {a} | {enlace(l, URL_LIC[l])} | [{t.replace('[', '(').replace(']', ')')}](https://sketchfab.com/3d-models/{u}) |" for e, q, a, t, u, l in MODELOS]
    plantilla = (R / "docs/_creditos.plantilla.md").read_text()
    (R / "CREDITOS.md").write_text(plantilla.replace("{{FOTOS}}", "\n".join(foto)).replace("{{MODELOS}}", "\n".join(mod)))
    with (R / "docs/registro.csv").open("w", newline="", encoding="utf-8-sig") as s:
        w = csv.writer(s)
        w.writerow(["tipo", "escena", "descripción", "fecha", "autor", "licencia", "enlace de la licencia", "tratamiento", "ficha de origen", "archivo en el proyecto"])
        for k, (e, q, f, a, t) in FOTOS.items():
            w.writerow(["fotografía", e, q, f, a, *licencia(k), t, ficha(k), f"public/img/{k}.{'png' if k.startswith('jug_') else 'jpg'}" if k != "azt_ball" else "public/tex/balon_azteca.jpg"])
        for e, q, a, t, u, l in MODELOS:
            w.writerow(["modelo 3D", e, f"{q} («{t}»)", "", a, l, URL_LIC[l], "malla simplificada", f"https://sketchfab.com/3d-models/{u}", "public/modelos"])
        for e, q, a, u, n in MAPAS:
            w.writerow(["mapa", e, q, "", a, "", "", n, u, "public/tex"])
    print(len(FOTOS), "fotografías,", len(MODELOS), "modelos,", len(MAPAS), "mapa; GLB en el proyecto:", len(en_modelos), sorted(en_modelos))


main()
