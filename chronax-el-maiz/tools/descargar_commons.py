"""Descarga originales de Wikimedia Commons de forma pausada (la API limita mucho a IP compartidas).

Uso: python tools/descargar_commons.py tools/commons.json
commons.json: [{"archivo": "Nombre.jpg", "licencia": "...", "autor": "...", "descripcion": "..."}]
"""
import hashlib, json, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets-src" / "commons"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "ChronaxReelBot/1.0 (educational documentary; contact via project)"}

def url(name, width=None):
    n = name.replace(" ", "_")
    h = hashlib.md5(n.encode()).hexdigest()
    q = urllib.parse.quote(n)
    if width:  # miniaturas en tamaños estándar, como pide Wikimedia
        suf = ".png" if n.lower().endswith(".png") else ""
        return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}{suf}"
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"

items = json.loads(Path(sys.argv[1]).read_text())
for it in items:
    dst = OUT / it["archivo"].replace(" ", "_")
    if dst.exists() and dst.stat().st_size > 1000:
        continue
    wait = 20
    for attempt in range(12):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url(it["archivo"], it.get("miniatura")), headers=UA), timeout=120).read()
            dst.write_bytes(data)
            print("ok", it["archivo"], len(data), flush=True)
            break
        except Exception as e:
            print("espera", it["archivo"], e, flush=True)
            time.sleep(wait)
            wait = min(wait * 1.5, 240)
    time.sleep(30)
print("fin", flush=True)
