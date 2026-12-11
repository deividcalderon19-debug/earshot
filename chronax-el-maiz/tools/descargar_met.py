"""Descarga imágenes de dominio público (Open Access, CC0) del Metropolitan Museum of Art.

Uso: python tools/descargar_met.py <objectID> [<objectID> ...]
Guarda assets-src/met/<id>-<n>.jpg y añade la ficha a assets-src/met/fichas.json
"""
import json, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets-src" / "met"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 ChronaxReel/1.0"}
fichas_p = OUT / "fichas.json"
fichas = json.loads(fichas_p.read_text()) if fichas_p.exists() else {}

def get(url, binary=False):
    for i in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
            return r if binary else json.loads(r)
        except Exception as e:
            time.sleep(3 + i * 3)
    raise RuntimeError(url)

for oid in sys.argv[1:]:
    o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}")
    assert o.get("isPublicDomain"), f"{oid} no es de dominio público"
    urls = [o["primaryImage"]] + list(o.get("additionalImages") or [])
    files = []
    for n, u in enumerate(urls[:6]):
        f = OUT / f"{oid}-{n}.jpg"
        if not f.exists():
            f.write_bytes(get(u.replace(" ", "%20"), binary=True))
        files.append(f.name)
    fichas[oid] = {k: o.get(k) for k in ("title", "culture", "objectDate", "medium", "dimensions", "accessionNumber", "creditLine", "objectURL", "primaryImage", "department", "geographyType", "city", "state", "country", "region", "subregion")}
    fichas[oid]["licencia"] = "CC0 (Open Access, The Metropolitan Museum of Art)"
    fichas[oid]["archivos"] = files
    print(oid, o["title"], len(files))
fichas_p.write_text(json.dumps(fichas, ensure_ascii=False, indent=2))
