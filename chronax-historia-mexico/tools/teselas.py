"""Descarga teselas de elevación (Terrain Tiles, AWS Open Data, formato Terrarium) y capas de Natural Earth.
Uso: python tools/teselas.py CARPETA_TESELAS CARPETA_NE"""
import io, math, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests
T, N = map(Path, sys.argv[1:3]); s = requests.Session(); s.headers["User-Agent"] = "historical-map-relief/1.0"
def rango(z, lo0, lo1, la0, la1):
    n = 2 ** z; X = lambda lo: int((lo + 180) / 360 * n); Y = lambda la: int((1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n)
    return [(z, x, y) for x in range(X(lo0), min(n - 1, X(lo1)) + 1) for y in range(max(0, Y(la1)), min(n - 1, Y(la0)) + 1)]
BASES = dict(mundo=(4, -180, 179.9, -85, 85), norte=(6, -128, -58, -14, 56), mexico=(7, -119, -85, -2, 36.5), meso=(8, -107.5, -86.5, 13.5, 24), centro=(9, -101.5, -95, 16.4, 22.8), europa=(5, -26, 46, 30, 63))
def baja(q):
    f = T / "{}_{}_{}.png".format(*q)
    if f.exists(): return 0
    for i in range(5):
        r = s.get("https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{}/{}/{}.png".format(*q), timeout=30)
        if r.ok: f.write_bytes(r.content); return 1
        time.sleep(1 + i)
    print("falta", q); return 0
if __name__ == "__main__":
    L = [q for b in BASES.values() for q in rango(*b)]; print(len(L), "teselas"); 
    with ThreadPoolExecutor(12) as e: print(sum(e.map(baja, L)), "nuevas")
    for esc, cat, n in (("10m", "cultural", "admin_0_countries"), ("10m", "cultural", "admin_1_states_provinces"), ("10m", "physical", "rivers_lake_centerlines"), ("50m", "physical", "land"), ("10m", "physical", "lakes")):
        f = N / f"ne_{esc}_{n}"
        if not f.exists(): r = s.get(f"https://naturalearth.s3.amazonaws.com/{esc}_{cat}/ne_{esc}_{n}.zip", timeout=90); r.raise_for_status(); f.mkdir(); zipfile.ZipFile(io.BytesIO(r.content)).extractall(f); print(f.name)
