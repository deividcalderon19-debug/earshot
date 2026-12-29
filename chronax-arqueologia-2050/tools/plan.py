"""Lista de tomas. Cada una arranca con una palabra de la narración; la duración sale de src/data/timeline.json.

estado: doc = documentado · hip = reconstrucción hipotética · pro = proyección a 2050 · esq = animación esquemática o simulación
clip:   nombre del archivo en public/clips (sin extensión)
"""
import json, re, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parent.parent; T = json.loads((R / "src/data/timeline.json").read_text()); E = {e["id"]: e for e in T["escenas"]}
def norma(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
def dice(e, w, n=1):
    for p in E[e]["palabras"]:
        if norma(p["w"]) == norma(w):
            n -= 1
            if not n: return p["s"]
    raise SystemExit(f"no está «{w}» en {e}")
# (id, escena, palabra o segundo absoluto, repetición, adelanto en s, estado)
L = [
 ("sol1906", "s1", 0., 0, 0, "doc"), ("teo_vuelo", "s1", "año", 1, .25, "hip"), ("arqueologa", "s1", "arqueóloga", 1, .35, "pro"), ("holograma", "s1", "ocultas", 1, .15, "pro"), ("teo_calzada", "s1", "reconstruye", 1, .15, "hip"), ("red1", "s1", "estudia", 1, .15, "esq"), ("excava", "s1", "Aunque", 1, .1, "doc"), ("titulo", "s1", "posibilidades", 1, .75, "hip"),
 ("avion", "s2", E["s2"]["ini"], 0, 0, "esq"), ("pulsos", "s2", "Mediante", 1, .15, "esq"), ("mapa_tab", "s2", "Tabasco", 1, .55, "doc"), ("aguada", "s2", "Aguada", 1, .2, "doc"), ("mapa_cam", "s2", "Campeche", 1, .55, "doc"), ("ocomtun", "s2", "reconocimiento", 1, .15, "esq"), ("valeriana", "s2", "Valeriana", 1, .2, "doc"), ("paisaje", "s2", "2050", 1, .1, "pro"),
 ("trazo", "s3", E["s3"]["ini"], 0, 0, "esq"), ("detecta", "s3", "Actualmente", 1, .2, "esq"), ("tiestos", "s3", "futuro", 1, .6, "pro"), ("ceramica", "s3", "comparar", 1, .35, "pro"), ("bases", "s3", "grandes", 1, .2, "pro"), ("campo", "s3", "embargo", 1, .45, "pro"),
 ("laboratorio", "s4", E["s4"]["ini"], 0, 0, "doc"), ("adn", "s4", "2024", 1, .5, "esq"), ("chichen", "s4", "enterrados", 1, .15, "doc"), ("isotopos", "s4", "técnicas", 1, .35, "esq"), ("obsidiana", "s4", "caracterización", 1, .2, "esq"), ("intercambio", "s4", "movilidad", 1, .3, "esq"), ("equipo", "s4", "2050", 1, .5, "pro"), ("adn2", "s4", "historia", 1, .3, "pro"),
 ("quemada", "s5", E["s5"]["ini"], 0, 0, "doc"), ("areas", "s5", "También", 1, .3, "esq"), ("centro", "s5", "dinámica", 1, .1, "doc"), ("occidente", "s5", "centro", 1, -.42, "doc"), ("norte", "s5", "Norte", 1, .05, "doc"), ("redes", "s5", "fundamentales", 1, .2, "esq"),
 ("digital", "s6", E["s6"]["ini"], 0, 0, "esq"), ("teo_aereo", "s6", "UNAM", 1, .2, "hip"), ("tingambato", "s6", "Tingambato", 1, .25, "doc"), ("teo_ra", "s6", "2050", 1, .5, "pro"), ("galeria", "s6", "explorar", 1, .2, "pro"), ("juego", "s6", "videojuegos", 1, .2, "pro"), ("estudiantes", "s6", "enseñar", 1, .3, "pro"),
 ("barro", "s7", E["s7"]["ini"], 0, 0, "doc"), ("ekbalam", "s7", "Experiencias", 1, .1, "doc"), ("ekbalam2", "s7", "involucrar", 1, .2, "doc"), ("comunidad", "s7", "arqueología", 1, .35, "pro"), ("topografa", "s7", "participen", 1, .25, "pro"), ("taller", "s7", "interpretación", 1, .35, "pro"),
 ("erosion", "s8", E["s8"]["ini"], 0, 0, "esq"), ("ciudad", "s8", "climático", 1, .1, "doc"), ("saqueo", "s8", "saqueo", 1, .2, "esq"), ("sierra1", "s8", "Sierra", 1, .5, "doc"), ("sierra2", "s8", "conservar", 1, .2, "doc"), ("restauradora", "s8", "arqueología", 1, .3, "pro"), ("panel", "s8", "comprometida", 1, .3, "pro"),
 ("atardecer", "s9", E["s9"]["ini"], 0, 0, "pro"), ("antes", "s9", "esencia", 1, .3, "doc"), ("ahora", "s9", "comprender", 1, .2, "pro"), ("aerea", "s9", "arqueología", 2, .5, "doc"), ("teo_alta", "s9", "construir", 1, .25, "hip"), ("cierre", "cierre", E["cierre"]["ini"], 0, .0, "hip"),
]
COLA = .5                                                   # s de más en cada clip para el fundido siguiente
def plan():
    o = []
    for i, (k, e, w, n, a, st) in enumerate(L): t = w if isinstance(w, float) else dice(e, w, n) - a; o.append(dict(id=k, escena=e, ini=round(t * 30) / 30, estado=st))
    for i, x in enumerate(o): f = o[i + 1]["ini"] if i + 1 < len(o) else T["duracion"]; x["fin"] = f; assert f - x["ini"] > 1, x; x["clip"] = round(f - x["ini"] + (COLA if i + 1 < len(o) else 0), 3)
    return o
if __name__ == "__main__":
    o = plan(); (R / "src/data/tomas.json").write_text(json.dumps(o, ensure_ascii=False, indent=1)); print(len(o), "tomas"); print("  ".join(f"{x['id']} {x['ini']:.1f} ({x['fin'] - x['ini']:.1f})" for x in o))
