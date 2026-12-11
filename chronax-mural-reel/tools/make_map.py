"""Recorta Natural Earth (dominio público) al área de Mesoamérica y escribe trazos SVG para el mapa animado."""
import json, math, pathlib, sys
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union

ROOT = pathlib.Path(__file__).resolve().parent.parent
NE = pathlib.Path(sys.argv[1])
LON0, LON1, LAT0, LAT1 = -106.0, -84.5, 13.2, 24.6
W = 1000.0
KX = math.cos(math.radians(19))
SCALE = W / ((LON1 - LON0) * KX)
H = round((LAT1 - LAT0) * SCALE)

def proj(lon, lat):
    return ((lon - LON0) * KX * SCALE, (LAT1 - lat) * SCALE)

def path_of(geom, tol):
    geom = geom.simplify(tol, preserve_topology=True)
    parts = []
    polys = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    for p in polys:
        if p.geom_type != "Polygon" or p.area < 0.002:
            continue
        for ring in [p.exterior, *p.interiors]:
            pts = [proj(x, y) for x, y in ring.coords]
            parts.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(parts)

def lines_of(geom, tol):
    geom = geom.simplify(tol)
    lines = [geom] if geom.geom_type == "LineString" else list(getattr(geom, "geoms", []))
    out = []
    for l in lines:
        if l.geom_type != "LineString" or l.length < 0.05:
            continue
        out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in (proj(*c) for c in l.coords)))
    return out

clip = box(LON0 - 1, LAT0 - 1, LON1 + 1, LAT1 + 1)
land = unary_union([shape(f["geometry"]).intersection(clip) for f in json.load(open(NE / "land.geojson"))["features"] if shape(f["geometry"]).intersects(clip)])
lakes = [shape(f["geometry"]) for f in json.load(open(NE / "lakes.geojson"))["features"]]
lakes = unary_union([l.intersection(clip) for l in lakes if l.intersects(clip) and l.area > 0.05])
if not lakes.is_empty:
    land = land.difference(lakes)

borders = []
cs = [shape(f["geometry"]).intersection(clip) for f in json.load(open(NE / "countries.geojson"))["features"]
      if f["properties"]["ADM0_A3"] in ("MEX", "GTM", "BLZ", "HND", "SLV") and shape(f["geometry"]).intersects(clip)]
# Fronteras internas: contorno de cada país menos la costa
coast = land.boundary
for c in cs:
    b = c.boundary.difference(coast.buffer(0.08))
    borders += lines_of(b, 0.02)

SITES = [  # coordenadas aproximadas de las zonas arqueológicas
    {"id": "teotihuacan", "name": "Teotihuacán", "lat": 19.6925, "lon": -98.8438},
    {"id": "cacaxtla", "name": "Cacaxtla", "lat": 19.2447, "lon": -98.3400},
    {"id": "montealban", "name": "Monte Albán", "lat": 17.0436, "lon": -96.7678},
    {"id": "tajin", "name": "El Tajín", "lat": 20.4483, "lon": -97.3781},
    {"id": "bonampak", "name": "Bonampak", "lat": 16.7036, "lon": -91.0647},
    {"id": "tulum", "name": "Tulum", "lat": 20.2147, "lon": -87.4289},
]
for s in SITES:
    s["x"], s["y"] = [round(v, 1) for v in proj(s["lon"], s["lat"])]
WATER = [
    {"name": "Golfo de México", "x": proj(-94.2, 22.6)[0], "y": proj(-94.2, 22.6)[1]},
    {"name": "Océano Pacífico", "x": proj(-101.0, 15.0)[0], "y": proj(-101.0, 15.0)[1]},
    {"name": "Mar Caribe", "x": proj(-85.6, 17.0)[0], "y": proj(-85.6, 17.0)[1]},
]
out = {"width": W, "height": H, "land": path_of(land, 0.012), "borders": borders, "sites": SITES, "water": WATER,
       "credit": "Cartografía: Natural Earth (dominio público)"}
(ROOT / "src/data").mkdir(parents=True, exist_ok=True)
(ROOT / "src/data/map.json").write_text(json.dumps(out, ensure_ascii=False))
print("mapa", W, H, len(out["land"]), "caracteres;", len(borders), "fronteras")
for s in SITES: print(s["name"], s["x"], s["y"])
