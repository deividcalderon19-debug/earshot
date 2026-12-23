"""Descarga las fotografías de Wikimedia Commons y registra autor, licencia y ficha.

  python3 tools/fotos.py [clave ...]     lee data/fotos.json, escribe fuentes/fotos/ y data/fotos_meta.json
"""
import hashlib, html, json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

R = pathlib.Path(__file__).resolve().parent.parent
UA = "ReelResearch/1.0 (educational video research script)"
LISTA = json.loads((R / "data/fotos.json").read_text())
DEST = R / "fuentes/fotos"; DEST.mkdir(parents=True, exist_ok=True)

def pide(url):
    for i in range(7):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=50) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): raise
            time.sleep(int(e.headers.get("retry-after") or 3) + 1 + i)
        except Exception:
            time.sleep(2 + 2 * i)
    raise RuntimeError("sin respuesta: " + url)

def limpio(s):
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s or "", flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()

def ficha(f):
    p = pide("https://commons.wikimedia.org/wiki/" + urllib.parse.quote(f.replace(" ", "_"), safe=":_(),'-")).decode("utf-8", "replace").replace("&#95;", "_")
    celda = lambda i: limpio((re.search(rf'id="fileinfotpl_{i}"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', p, re.S) or [None, ""])[1])[:300]
    tam = re.search(r"\(([\d,\.]+) × ([\d,\.]+) pixels", p)
    return dict(archivo=f, pagina="https://commons.wikimedia.org/wiki/" + f.replace(" ", "_"),
                licencia=sorted({limpio(x) for x in re.findall(r'<span class="licensetpl_short"[^>]*>(.*?)</span>', p, re.S)}),
                autor=celda("aut"), fuente=celda("src"), fecha=celda("date"), descripcion=celda("desc"),
                ancho=int(re.sub(r"[,.]", "", tam[1])) if tam else 0)

def baja(k):
    f = LISTA[k]; destino = DEST / f"{k}.jpg"; m = META.get(k)
    try:
        if not m or m["archivo"] != f or not m["licencia"]: m = ficha(f)
        if not destino.exists():
            n = f[5:].replace(" ", "_"); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
            w = next((x for x in (1920, 1280, 960) if x < m["ancho"]), None)
            ruta = f"{h[0]}/{h[:2]}/{q}"
            url = f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{ruta}/{w}px-{q}" if w else f"https://upload.wikimedia.org/wikipedia/commons/{ruta}"
            destino.write_bytes(pide(url))
        return k, m, None
    except Exception as e:
        return k, m, str(e)[:120]

mp = R / "data/fotos_meta.json"
META = json.loads(mp.read_text()) if mp.exists() else {}
claves = sys.argv[1:] or [k for k in LISTA if not META.get(k, {}).get("licencia") or not (DEST / f"{k}.jpg").exists()]
with ThreadPoolExecutor(3) as ex:
    for k, m, err in ex.map(baja, claves):
        if m: META[k] = m
        print("ERROR" if err else "ok", k, err or "", m and m["licencia"], (m or {}).get("autor", "")[:50], flush=True)
        mp.write_text(json.dumps(META, ensure_ascii=False, indent=1))
