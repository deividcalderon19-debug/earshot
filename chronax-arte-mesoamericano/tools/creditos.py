"""Escribe CREDITOS.md a partir de data/fotos_meta.json y data/modelos_meta.json.   Uso: python tools/creditos.py"""
import json
import pathlib

R = pathlib.Path(__file__).resolve().parent.parent
F, M = (json.loads((R / f"data/{k}_meta.json").read_text()) for k in ("fotos", "modelos"))
URL = {"CC0": "https://creativecommons.org/publicdomain/zero/1.0/", **{f"CC {t} {v}": f"https://creativecommons.org/licenses/{t.lower()}/{v}/" for t in ("BY", "BY-SA") for v in ("2.0", "2.5", "3.0", "4.0")}}
lic = lambda x: f"[{x}]({URL[x]})"
FOTOS = [  # escena, clave, rótulo, tratamiento
    ("2", "fig_d1", "Figurilla femenina con tocado, Tlatilco (1990.137)", "recorte de silueta"), ("2", "fig_457", "Figurilla, Tlatilco (1952.457)", "recorte de silueta"), ("2", "fig_456", "Figurilla, Tlatilco (1952.456)", "recorte de silueta"),
    ("3", "tajin", "El Tajín, Veracruz", "encuadre"), ("3", "palenque", "Palenque, Chiapas", "encuadre"), ("3", "montealban", "Monte Albán, Oaxaca", "encuadre"), ("3", "tikal", "Templo I de Tikal", "encuadre"),
    ("3, 4, 8", "glifos_muro", "Glifos de Yaxchilán, MNA", "relieve calculado a partir de la luminosidad"), ("3, 8", "tepantitla_sacerdote", "Mural de Tepantitla, Teotihuacán", "encuadre"),
    ("4", "serpiente_teo", "Templo de la Serpiente Emplumada, Teotihuacán", "encuadre"), ("4", "tlalocan", "Mural de Tepantitla (figuras humanas)", "encuadre, saturación reducida"), ("4", "pakal_b", "Retrato de un noble maya, Museo de Sitio de Palenque", "encuadre"),
    ("5, 8", "cacaxtla_ave", "Hombre-ave, mural de Cacaxtla", "encuadre"), ("5", "xochi_serpiente", "Serpiente emplumada, Xochicalco", "relieve calculado a partir de la luminosidad"),
    ("6, 8", "nuttall", "Códice Nuttall, Museo Británico", "páginas enderezadas y montadas en un biombo 3D"), ("6", "copa_cholula", "Copa policroma de Cholula, Cleveland Museum of Art", "recorte de silueta"), ("6", "disco_oro", "Disco con mosaico de turquesa, MNA", "recorte de silueta"), ("6", "bezote_oro", "Bezote de oro en forma de serpiente, The Metropolitan Museum of Art", "recorte de silueta"),
    ("7, 8", "piedra_sol", "Piedra del Sol, MNA", "relieve calculado a partir de la luminosidad"), ("7", "tizoc", "Piedra de Tízoc, MNA", "relieve calculado a partir de la luminosidad"),
]
AUTOR = {"piedra_sol": "Anagoria", "tizoc": "Gary Todd", "fig_d1": "Cleveland Museum of Art", "fig_457": "Cleveland Museum of Art", "fig_456": "Cleveland Museum of Art"}
MODELOS = [("1", "olmec_carrollths", "Cabeza colosal 6 de San Lorenzo (el escaneo cubre el frente; el volumen posterior se completó con una forma lisa)"), ("1, 4, 8", "tikal31", "Estela 31 de Tikal, réplica de la Sala Teotihuacana del MNA"), ("1, 4, 8", "incensario_vk", "Máscara de incensario, Teotihuacán (1935.08.2774)"), ("4", "mask_anim", "Máscara de incensario, Teotihuacán (1935.08.2777)"),
    ("1, 7, 8", "coatlicue", "Coatlicue"), ("2", "olmec_fig_kislak", "Figura sentada, Las Bocas, Puebla"), ("2, 8", "olmec_big2", "Cabeza colosal olmeca, Museo de Antropología de Xalapa (se retiró el piso de la sala)"), ("4", "yax11", "Estela 11 de Yaxchilán"), ("4", "pakal_tok", "Cabeza de K’inich Janaab’ Pakal, vaciado del Museo Peabody de Harvard")]
o = ["""# Créditos, licencias y bibliografía

Reel «El arte mesoamericano: imágenes, poder y cosmovisión», Chronax.

## Fuente principal

Pasztory, Esther. «El arte», pp. 315-370, en el tomo *Aspectos fundamentales de la tradición cultural mesoamericana*.

El PDF recibido no incluye portada ni página legal. Todo indica que el capítulo pertenece a la *Historia antigua de México* (vol. IV, coordinado por Linda Manzanilla y Leonardo López Luján; INAH, UNAM y Miguel Ángel Porrúa, 2001), pero esa ficha no pudo confirmarse en una fuente en línea. Debe cotejarse con el ejemplar impreso antes de citarla.

## Fotografías

Todas proceden de Wikimedia Commons. MNA: Museo Nacional de Antropología, Ciudad de México.
""", "| Escena | Obra | Autor | Licencia | Tratamiento | Archivo |", "|---|---|---|---|---|---|"]
for e, k, r, t in FOTOS:
    f = F[k]; o.append(f"| {e} | {r} | {AUTOR.get(k) or f['autor']} | {lic([x for x in f['licencia'] if x in URL][0])} | {t} | [{f['archivo'][5:]}]({f['pagina'].replace('(', '%28').replace(')', '%29')}) |")
o += ["""
## Modelos 3D de obras existentes

Escaneos publicados en Sketchfab y descargados del conjunto Objaverse. Se simplificó la malla y se añadió iluminación propia.
""", "| Escena | Obra | Autor | Licencia | Enlace |", "|---|---|---|---|---|"]
for e, k, r in MODELOS:
    m = M[k]; o.append(f"| {e} | {r} | {m['autor']} | {lic(m['licencia'])} | [{m['titulo']}]({m['url']}) |")
o.append((R / "data/creditos_notas.md").read_text())
(R / "CREDITOS.md").write_text("\n".join(o)); print(len(FOTOS), "fotografías,", len(MODELOS), "modelos")
