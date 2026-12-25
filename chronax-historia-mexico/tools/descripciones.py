"""Textos para la descripción de cada video, con las atribuciones que exigen las licencias CC BY y CC BY-SA.
python tools/descripciones.py → entregables/descripciones/*.txt"""
import json, re, runpy
from pathlib import Path
R = Path(__file__).resolve().parent.parent; S = R / "entregables/descripciones"; S.mkdir(parents=True, exist_ok=True)
C = runpy.run_path(str(R / "tools/creditos.py")); F, TIT, autor = C["F"], C["TIT"], C["autor"]
T = json.load(open(R / "src/data/timeline.json"))["scenes"]; G = (R / "src/guion.ts").read_text()
FUENTE = "González y González, Luis. 2009. Viaje por la historia de México. Quinta edición. Secretaría de Educación Pública y Editorial Clío, México."
TEXTO = {
    0: ("México: un viaje a través de su historia", "Recorrido por la historia de México, del poblamiento del territorio a la entrada en vigor del Tratado de Libre Comercio en 1994."),
    1: ("Acto I. El México prehispánico", "De los primeros pobladores y la domesticación del maíz a la Triple Alianza, con paradas en La Venta, Teotihuacan, Monte Albán, el Occidente, Tula, Chichén Itzá y Tzintzuntzan."),
    2: ("Acto II. La Conquista y la Nueva España", "De las expediciones atlánticas a las reformas borbónicas: la guerra contra Tenochtitlan, la evangelización, la minería de plata, el tributo y el barroco."),
    3: ("Acto III. La Independencia y la construcción del Estado mexicano", "De la crisis de 1808 a la República Restaurada, con la guerra de 1846 a 1848, la Reforma y la intervención francesa."),
    4: ("Acto IV. Del Porfiriato a la Revolución", "Los ferrocarriles y la inversión extranjera, el despojo de tierras, las huelgas, el levantamiento de 1910 y la Constitución de 1917."),
    5: ("Acto V. El México del siglo XX", "De la reconstrucción posrevolucionaria al TLCAN: el reparto agrario, la expropiación petrolera, el crecimiento urbano, el movimiento de 1968 y la crisis de 1982."),
}
corte = {m[1]: m.start() for m in re.finditer(r"^\t(e\d\d):", G, re.M)}; ids = sorted(corte, key=corte.get)
def fotos(e):
    i = ids.index(e); t = G[corte[e]:corte[ids[i + 1]] if i + 1 < len(ids) else len(G)]
    k = [m for m in re.findall(r"['\"](\w+)['\"]", t) if m in F]
    if "'cine'" in t: k += [q for q in F if q.startswith("cine_")]
    return k
def texto(a):
    E = [e["id"] for e in T if e["id"] in corte and (a == 0 or (e["acto"] == a and e["id"] != "e32"))]
    K = list(dict.fromkeys(k for e in E for k in fotos(e))); cc = [k for k in K if F[k]["licencia"].startswith("CC BY") or F[k]["licencia"].lower() == "attribution"]
    t, s = TEXTO[a]; L = [t if a == 0 else f"México: un viaje a través de su historia\n{t}", "", s, "", "Fuente principal:", FUENTE, "", "Las escenas rotuladas «Reconstrucción hipotética» son modelos digitales. Narración con voz sintética.", "", "Imágenes con atribución:"]
    for k in cc:
        l = F[k]["licencia"]; L.append(f"{TIT.get(k) or F[k]['corto'] or F[k]['titulo']}, {autor(k) or 'sin autor registrado'} ({'uso con atribución' if l.lower() == 'attribution' else l}) {F[k]['url']}")
    if a in (0, 1): L.append("Escaneo 3D de cabeza colosal olmeca, rmark (CC BY 4.0)")
    L += ["", "Relieve de los mapas: Mapzen Terrain Tiles. Costas y ríos: Natural Earth.", f"Las otras {len(K) - len(cc)} imágenes son de dominio público, CC0 o sin restricciones conocidas."]
    f = S / ("documental.txt" if a == 0 else f"acto-{a}.txt"); f.write_text("\n".join(L) + "\n"); print(f.name, len(K), "imágenes,", len(cc), "con atribución,", len(f.read_text()), "caracteres")
for a in range(6): texto(a)
