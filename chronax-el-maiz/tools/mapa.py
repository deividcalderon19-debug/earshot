"""Proyecta datos de Natural Earth (dominio público) a trazos SVG para el mapa animado.

Uso: python tools/mapa.py <carpeta con geojson de Natural Earth>
Salida: src/data/mapa.json
Proyección: equirectangular con corrección por coseno de la latitud central (suficiente a esta escala).
"""
import json, math, sys
from pathlib import Path

GEO = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parent.parent
# Encuadre: México completo con algo de margen
LON0, LON1, LAT0, LAT1 = -118.6, -86.0, 13.6, 33.4
W = 1000.0
K = math.cos(math.radians(23.5))
H = W * (LAT1 - LAT0) / ((LON1 - LON0) * K)

def proj(lon, lat):
    x = (lon - LON0) / (LON1 - LON0) * W
    y = (LAT1 - lat) / (LAT1 - LAT0) * H
    return x, y

def simplify(pts, tol):
    # Douglas-Peucker
    if len(pts) < 3:
        return pts
    def d(p, a, b):
        (x, y), (x1, y1), (x2, y2) = p, a, b
        dx, dy = x2 - x1, y2 - y1
        if dx == dy == 0:
            return math.hypot(x - x1, y - y1)
        return abs(dy * x - dx * y + x2 * y1 - y2 * x1) / math.hypot(dx, dy)
    dmax, idx = 0, 0
    for i in range(1, len(pts) - 1):
        dd = d(pts[i], pts[0], pts[-1])
        if dd > dmax:
            dmax, idx = dd, i
    if dmax > tol:
        return simplify(pts[: idx + 1], tol)[:-1] + simplify(pts[idx:], tol)
    return [pts[0], pts[-1]]

def ring_path(ring, tol, closed=True):
    pts = [proj(lon, lat) for lon, lat in ring]
    pts = simplify(pts, tol)
    if len(pts) < (3 if closed else 2):
        return ""
    s = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return s + ("Z" if closed else "")

def geom_path(g, tol, closed=True):
    t = g["type"]
    if t == "Polygon":
        polys = [g["coordinates"]]
    elif t == "MultiPolygon":
        polys = g["coordinates"]
    elif t == "LineString":
        return ring_path(g["coordinates"], tol, False)
    elif t == "MultiLineString":
        return " ".join(ring_path(l, tol, False) for l in g["coordinates"])
    else:
        return ""
    out = []
    for poly in polys:
        for ring in poly[:1]:  # sin huecos
            # descarta islas diminutas
            xs = [proj(*p) for p in ring]
            minx = min(x for x, _ in xs); maxx = max(x for x, _ in xs)
            miny = min(y for _, y in xs); maxy = max(y for _, y in xs)
            if (maxx - minx) * (maxy - miny) < 2:
                continue
            out.append(ring_path(ring, tol, closed))
    return " ".join(p for p in out if p)

countries = json.loads((GEO / "ne_50m_admin_0_countries.geojson").read_text())
states = json.loads((GEO / "ne_10m_admin_1_states_provinces.geojson").read_text())
rivers = json.loads((GEO / "ne_10m_rivers_lake_centerlines.geojson").read_text())

out = {"width": W, "height": round(H, 1), "bbox": [LON0, LAT0, LON1, LAT1], "paises": {}, "estados": {}, "rios": {}, "sitios": {}}
for f in countries["features"]:
    n = f["properties"]["ADMIN"]
    if n in ("Mexico", "United States of America", "Guatemala", "Belize", "Honduras", "El Salvador", "Cuba"):
        out["paises"][n] = geom_path(f["geometry"], 0.6)
for f in states["features"]:
    p = f["properties"]
    if p.get("admin") == "Mexico":
        out["estados"][p["name"]] = geom_path(f["geometry"], 0.5)
for f in rivers["features"]:
    n = f["properties"].get("name")
    if n in ("Balsas",):
        out["rios"].setdefault(n, [])
        out["rios"][n].append(geom_path(f["geometry"], 0.25, closed=False))

# Ubicaciones aproximadas (grado decimal), solo para marcar en el mapa
for nombre, lon, lat in [
    ("Guerrero (rótulo)", -100.0, 17.6),
    ("Valle de Tehuacán, Puebla", -97.39, 18.46),
    ("Guilá Naquitz, Oaxaca", -96.36, 16.94),
]:
    x, y = proj(lon, lat)
    out["sitios"][nombre] = [round(x, 1), round(y, 1)]

(ROOT / "src" / "data" / "mapa.json").write_text(json.dumps(out, ensure_ascii=False))
print("estados:", len(out["estados"]), "rios:", {k: len(v) for k, v in out["rios"].items()}, "H:", round(H, 1))
print("Guerrero bbox chars:", len(out["estados"].get("Guerrero", "")))
