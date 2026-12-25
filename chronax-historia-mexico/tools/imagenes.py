"""Descarga las imágenes elegidas y deja constancia de autoría, procedencia y licencia.
tools/imagenes.json: clave → {titulo, autor, fecha, licencia, url (archivo), ficha (página de la fuente), corto, recorte?}
Uso: python tools/imagenes.py [clave …]   → public/img/<clave>.jpg y src/data/fotos.json"""
import io, json, os, re, sys, time
from pathlib import Path
import requests
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
R = Path(__file__).resolve().parent.parent; L = json.loads((R / "tools/imagenes.json").read_text()); D = R / "public/img"; D.mkdir(exist_ok=True)
s = requests.Session(); s.headers["User-Agent"] = "historical-documentary-assets/1.0"
PASOS = [960, 1280, 1920, 3840]  # anchos que Wikimedia publica como miniatura estándar (https://w.wiki/GHai)
sys_max = os.environ.get("ANCHO", "3840")  # ANCHO=1920 para una primera pasada ligera
def direccion(o):
    """Wikimedia pide usar sus miniaturas en vez de los originales: toma la menor que cubre 1080 x 1920"""
    if not o.get("mini"): return o["url"]
    w, h = o["w"], o["h"]; meta = max(1500, 2050 * w / h); c = [p for p in PASOS if p < w]
    if not c: return re.sub(r"\d+px-(?=[^/]*$)", "500px-", o["mini"]) if os.environ.get("CHICAS") else o["url"]  # originales pequeños; CHICAS=1 acepta la miniatura de 500 px
    p = next((p for p in c if p >= min(meta, w)), c[-1]); p = min(p, int(sys_max)); return re.sub(r"\d+px-(?=[^/]*$)", f"{p}px-", o["mini"])
def baja(u):
    for i in range(4):
        r = s.get(u, timeout=60)
        if r.ok: return r.content
        e = int(r.headers.get("retry-after", "0") or 0)
        if e > 120: raise RuntimeError(f"{r.status_code}: el servidor pide esperar {e} s")
        time.sleep(e + 5 * (i + 1))
    raise RuntimeError(f"{r.status_code} {u}")
for k, o in L.items():
    f = D / f"{k}.jpg"
    if f.exists() or (sys.argv[1:] and k not in sys.argv[1:]): continue
    try:
        im = ImageOps.exif_transpose(Image.open(Path(o["local"]) if o.get("local") else io.BytesIO(baja(direccion(o))))); im = im.convert("RGB")
        if o.get("recorte"): a, b, c, d = o["recorte"]; w, h = im.size; im = im.crop((int(a * w), int(b * h), int(c * w), int(d * h)))
        im.thumbnail((3400, 3400), Image.LANCZOS); im.save(f, quality=92); print(k, im.size, flush=True); time.sleep(1.5)
    except Exception as e: print("ERR", k, str(e)[:160], flush=True)
J = {k: dict(w=Image.open(D / f"{k}.jpg").width, h=Image.open(D / f"{k}.jpg").height, titulo=o["titulo"], autor=o["autor"], fecha=o["fecha"], licencia=o["licencia"], url=o["ficha"], corto=o.get("corto", "")) for k, o in L.items() if (D / f"{k}.jpg").exists()}
(R / "src/data/fotos.json").write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(len(J), "imágenes registradas de", len(L))
