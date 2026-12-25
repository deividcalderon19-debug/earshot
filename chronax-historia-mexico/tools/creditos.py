"""Créditos: src/data/creditos.json (los que se ven al final), CREDITOS.md y manifiesto de imágenes, a partir de las fotografías realmente usadas."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent; F = json.load(open(R / "src/data/fotos.json")); G = (R / "src/guion.ts").read_text() + (R / "src/components/Docs.tsx").read_text()
usadas = [k for k in F if re.search(rf"['\"]{k}['\"]", G)]
corta = lambda s, n: s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"
def grupo(l): return "uso con atribución" if l.lower() == "attribution" else "Dominio público" if "público" in l or "PD" in l else ("Biblioteca del Congreso, sin restricciones conocidas" if "Congress" in l else ("Sin restricciones conocidas" if "restricciones" in l else l))
# Rótulos de créditos corregidos a mano: título breve y autoría sin restos de la ficha original
TIT = {"piedra_sol": "Piedra del Sol, 1915", "ahuizote_1903": "El Hijo del Ahuizote, 1903", "florentino": "Códice Florentino, folio bilingüe", "moctezuma": "Moctezuma, Códice Florentino", "lacosa": "Carta de Juan de la Cosa, 1500", "juarez": "Benito Juárez", "periodico": "El Monitor Republicano, 1858", "regeneracion": "Regeneración, 1914"}
AUT = json.loads((R / "tools/autores.json").read_text())
SIN = re.compile(r"(sin autor|anónimo|pintor no|\(?unknown|неизвестен|unidentified|unattributed)", re.I)
def autor(k):
    if k in AUT: return AUT[k]
    a = F[k]["autor"] or ""
    if SIN.match(a): return ""
    a = re.sub(r"^(en:|Fotografía por: |Photo by |Series: )|,? \(?(author|publisher|Firm)\)?\.?$|, publisher$|\.$", "", a).strip()
    return a.split(",")[0] if len(a) > 34 else a
L = {}
for k in usadas:
    f = F[k]; t, a = TIT.get(k) or f["corto"] or f["titulo"], autor(k); s = corta(t + (f" · {a}" if a and a.lower() not in t.lower() and t.lower() not in a.lower() else ""), 84); g = L.setdefault(grupo(f["licencia"]), [])
    if s not in g: g.append(s)
orden = sorted(L, key=lambda g: (g != "Dominio público", "Congreso" not in g, g))
C = [{"h": "Narración", "l": ["Voz sintética es-MX-DaliaNeural, de Microsoft"]}, {"h": "Música y sonido", "l": ["Partitura original. Banco de sonidos MuseScore General (MIT)", "Efectos sintetizados con earshot"]},
     {"h": "Datos geográficos", "l": ["Relieve: Mapzen Terrain Tiles (SRTM, GMTED2010, ETOPO1)", "Costas y ríos: Natural Earth"]}, {"h": "Modelos tridimensionales", "l": ["Reconstrucciones hipotéticas propias, hechas en Blender", "Escaneo de cabeza colosal olmeca: rmark, CC BY 4.0"]},
     {"h": "Cerámica olmeca", "l": ["The Metropolitan Museum of Art, 316301 y 312156 (CC0)"]}] + [{"h": "Imágenes: " + g[0].lower() * (g[:2] not in ("CC", "Bi")) + g[0] * (g[:2] in ("CC", "Bi")) + g[1:], "l": L[g]} for g in orden]
json.dump(C, open(R / "src/data/creditos.json", "w"), ensure_ascii=False, indent=1)
M = ["# Créditos de imagen", "", "Fichas tomadas de la página de cada archivo. La columna «Clave» es el nombre del archivo en `public/img/`.", "", "| Clave | Título en la fuente | Autoría | Fecha | Licencia | Procedencia |", "|---|---|---|---|---|---|"]
esc = lambda s: str(s or "").replace("|", "/").replace("\n", " ")
for k in usadas: f = F[k]; M.append(f"| {k} | {esc(f['titulo'])} | {esc(AUT[k] if AUT.get(k) and re.match('sin autor', f['autor'], re.I) else f['autor'])} | {esc(f['fecha'])} | {esc(f['licencia'])} | [ficha]({f['url'].replace(' ', '_').replace('(', '%28').replace(')', '%29')}) |")
(R / "docs").mkdir(exist_ok=True); (R / "docs/creditos_imagenes.md").write_text("\n".join(M) + "\n"); print(len(usadas), "imágenes en uso de", len(F), {g: len(v) for g, v in L.items()})
