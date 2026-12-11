"""Registro de fuentes y créditos: out/creditos.md y out/creditos.csv.

Lee el registro de imágenes usado por el video (src/data/images.json), los metadatos de Commons
(data/commons_meta.json) y la lista de imágenes previstas (data/images_wanted.json) para dejar
constancia de lo que aparece en pantalla y de lo que quedó pendiente.
"""
import csv, json, re, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
reg = json.loads((ROOT / "src/data/images.json").read_text())
meta = json.loads((ROOT / "data/commons_meta.json").read_text())
wanted = json.loads((ROOT / "data/images_wanted.json").read_text())["priority"]
notes = json.loads((ROOT / "data/image_notes.json").read_text())
script = json.loads((ROOT / "data/script.json").read_text())

KIND = {"original": "Pintura original in situ", "sitio": "Fotografía del sitio", "museo": "Fragmento original en museo",
        "replica": "Réplica", "reconstruccion": "Reconstrucción", "maqueta": "Maqueta", "esquema": "Esquema gráfico"}
SCENES = {s["id"]: s["name"] for s in script["scenes"]}

def slug(name):
    s = re.sub(r"\.[A-Za-z]+$", "", name)
    s = urllib.parse.unquote(s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()[:70]

def clean(u):
    return (u or "").replace("&amp;", "&").split("?")[0]

rows = []
for key, r in reg.items():
    m = meta.get(key, {})
    rows.append({
        "estado": "en el video",
        "motivo": "",
        "clave": key,
        "tipo": KIND.get(r["kind"], r["kind"]),
        "titulo": r["title"],
        "autor": r.get("author") or m.get("author") or "",
        "licencia": r.get("license") or ", ".join(m.get("license") or []),
        "fecha": r.get("date") or m.get("date") or "",
        "fuente": r.get("source") or m.get("page") or "",
        "escena": SCENES.get(m.get("scene", ""), m.get("scene", "")),
        "descarga": m.get("descarga") or ("archivo del Met (Open Access)" if key.startswith("met-") else ""),
    })
seen = set(reg)
for scene, fname in wanted:
    k = slug(fname)
    if k in seen:
        continue
    seen.add(k)
    n = notes.get(k) if isinstance(notes.get(k), dict) else {}
    m = meta.get(k, {})
    size = m.get("size") or []
    if n.get("discard"):
        estado, motivo = "descartada", n["discard"]
    elif size and max(size) < 960:
        estado, motivo = "no incluida", f"resolución insuficiente ({size[0]} × {size[1]} px) para un plano de 1080 px de ancho"
    else:
        estado, motivo = "no incluida", "no se pudo descargar"
    rows.append({
        "estado": estado,
        "motivo": motivo,
        "clave": k,
        "tipo": KIND.get(n.get("kind", ""), n.get("kind", "")),
        "titulo": n.get("title", fname),
        "autor": m.get("author") or "",
        "licencia": ", ".join(m.get("license") or []),
        "fecha": m.get("date") or "",
        "fuente": m.get("page") or "https://commons.wikimedia.org/wiki/File:" + fname.replace(" ", "_"),
        "escena": SCENES.get(scene, scene),
        "descarga": m.get("descarga") or "",
    })
# descargadas y revisadas, pero fuera del montaje final
for k, n in notes.items():
    if k in seen or not isinstance(n, dict) or not n.get("discard"):
        continue
    m = meta.get(k, {})
    rows.append({
        "estado": "descartada", "motivo": n["discard"], "clave": k,
        "tipo": KIND.get(n.get("kind", ""), n.get("kind", "")), "titulo": n.get("title", k),
        "autor": m.get("author") or "", "licencia": ", ".join(m.get("license") or []), "fecha": m.get("date") or "",
        "fuente": m.get("page") or "", "escena": SCENES.get(m.get("scene", ""), m.get("scene", "")), "descarga": m.get("descarga") or "",
    })

out = ROOT / "out"
out.mkdir(exist_ok=True)
with open(out / "creditos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

used = [r for r in rows if r["estado"] == "en el video"]
pend = [r for r in rows if r["estado"] != "en el video"]

def skip_line(r):
    return f"- **{r['titulo']}** ({r['tipo'] or 'sin clasificar'}; {r['escena']}). {r['estado'].capitalize()}: {r['motivo']}. {author(r)}. {r['fuente']}"

def author(r):
    words = (r["autor"] or "").split()
    half = len(words) // 2
    if half and words[:half] == words[half:]:  # «Unknown author Unknown author»
        words = words[:half]
    return " ".join(words) or "autor sin registrar"

def img_line(r):
    parts = [author(r), r["licencia"] or "licencia por verificar", r["fecha"], r["fuente"]]
    return f"- **{r['titulo']}** ({r['tipo']}). " + ". ".join(p.strip().rstrip(".") for p in parts if p and p.strip())

md = f"""# La pintura mural en Mesoamérica: un mundo de color — fuentes y créditos

Reel vertical de Chronax (1080 × 1920, 30 fps). Este registro se genera con `python3 tools/build_credits.py`.

## Fuente documental

Arqueología Mexicana. 1995. *Pintura mural*. Vol. III, núm. 16, noviembre-diciembre. Editorial Raíces e Instituto Nacional de Antropología e Historia.

El PDF del número no pudo leerse en este entorno: el archivo de Google Drive es un escaneo sin capa de texto (la lectura devolvió vacío) y pesa 68 MB, por encima del límite de descarga de la herramienta. Los datos del guion y de las fichas se contrastaron con los textos de los mismos autores publicados en arqueologiamexicana.mx, consultados a través de resultados de búsqueda (fragmentos), no con el número impreso completo.

### Datos usados en pantalla y su respaldo

| Dato | Escena | Respaldo |
|---|---|---|
| Pintura al fresco y bruñido de enlucido y capas de color; morteros de cal; fondos rojos de hematita | Técnica | Diana Magaloni, «El fresco teotihuacano» y «Los colores de los murales teotihuacanos», arqueologiamexicana.mx |
| Tetitla, Tepantitla y Atetelco; felinos y personajes rituales | Teotihuacán | arqueologiamexicana.mx, artículos sobre los conjuntos teotihuacanos |
| Edificio B: Mural de la Batalla; Edificio A: personajes con atributos de ave y de jaguar; afinidades con Xochicalco, El Tajín y el área maya | Cacaxtla | arqueologiamexicana.mx, artículos sobre Cacaxtla |
| Tumbas 104, 105 y 112 entre las más notables; Tumba 105: procesión de 18 personajes | Monte Albán | arqueologiamexicana.mx, artículos sobre las tumbas de Monte Albán |
| Tajín Chico conserva restos de pintura mural | El Tajín | arqueologiamexicana.mx, artículos sobre El Tajín |
| Estructura 1 con tres cuartos; dedicación registrada en 791 d.C. (Cuarto 1); Cuarto 3: celebración de la victoria | Bonampak | arqueologiamexicana.mx, artículos sobre Bonampak |
| Templo de los Frescos; Posclásico tardío, 1250–1550 d.C.; estilo de la costa oriental | Tulum | arqueologiamexicana.mx, artículos sobre Tulum y la costa oriental |

### Afirmaciones del guion que conviene cotejar con el número impreso

El guion se respetó palabra por palabra. Estas frases no pudieron confirmarse en los fragmentos consultados:

- El Tajín: la lista de colores (rojos, azules, verdes y amarillos) y los «diseños de líneas entrelazadas y espirales» en la pintura.
- Tulum: la relación de la pintura con «la agricultura, la fertilidad y la cosmovisión».
- Monte Albán: el video menciona glifos asociados con los ocupantes, pero no propone lecturas de glifos concretos.

## Imágenes que aparecen en el video

{chr(10).join(img_line(r) for r in used) if used else '- (ninguna)'}

Cada imagen lleva en pantalla una etiqueta que indica si es pintura original, fotografía del sitio, fragmento de museo, réplica, reconstrucción o esquema gráfico.

Material derivado:

- **Trazo del mural teotihuacano** (escena de técnica): contorno calculado a partir de la fotografía del Met (`tools/make_lineart.py`). Ilustra el paso de trazado; no es un dibujo preparatorio original. Se rotula como esquema.
- **Greca escalonada y espiral** (El Tajín): esquema gráfico dibujado para el video. No reproduce un diseño concreto y se rotula como esquema.
- **Planta de la Estructura 1 de Bonampak**: esquema de tres cuartos, sin escala.
- **Mapa**: Natural Earth (dominio público), proyección y simplificación propias (`tools/make_map.py`).

## Imágenes revisadas y no incluidas

Las fotografías se descargaron de Wikimedia Commons como miniaturas de ancho estándar (960, 1280, 1920 o 3840 px) desde thumb.wikimedia.org, porque el servidor de originales respondía con límite de peticiones (HTTP 429). El ancho descargado de cada imagen consta en `creditos.csv`. Estas imágenes se revisaron y quedaron fuera:

{chr(10).join(skip_line(r) for r in pend) if pend else '- (ninguna)'}

## Audio

- **Narración**: voz sintética es-MX-DaliaNeural (Microsoft), generada con edge-tts 7.4.2 a +15 % de velocidad y −2 Hz de tono (`tools/tts.py`). Para un uso comercial conviene generar la voz con una cuenta propia de Azure Speech o de ElevenLabs y revisar sus condiciones.
- **Música**: compuesta por código para este video (`tools/make_music.py`): pedal en re dórico, percusión de marco suave, notas de viento espaciadas y reverberación. Obra original, sin muestras de terceros.
- **Efectos y ambientes** (viento, olas, selva, brisa, barridos, roce de brocha, página): earshot, renders por código de diseños aprendidos de grabaciones de dominio público; su licencia permite el uso libre de lo que genera.
- **Mezcla**: −14 LUFS integrados, pico real −1,5 dBTP; la música queda unos 15 dB por debajo de la voz durante la narración (`tools/mix_audio.py`).

## Tipografías

- Cormorant Garamond (títulos) e Inter (textos informativos y subtítulos), ambas con SIL Open Font License 1.1 (licencias en `public/fonts/`).

## Notas legales

- Las licencias Creative Commons cubren los derechos del fotógrafo. La reproducción de bienes arqueológicos de México con fines comerciales puede requerir autorización del INAH (Ley Federal sobre Monumentos y Zonas Arqueológicos, Artísticos e Históricos); para un uso divulgativo sin fines de lucro conviene, igualmente, citar la zona arqueológica y el museo.
- Las imágenes CC BY-SA obligan a atribuir y a compartir con la misma licencia la obra derivada que las incorpore. Este registro y los créditos de la descripción cubren la atribución.
- Remotion es gratuito para personas y empresas de hasta tres empleados; organizaciones mayores necesitan licencia de empresa.
"""
(out / "creditos.md").write_text(md, encoding="utf-8")
print(f"{len(used)} imágenes en el video, {len(pend)} revisadas y no incluidas")
