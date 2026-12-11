"""Descarga las imágenes elegidas de Commons, guarda sus créditos y una copia de trabajo.

Pide al servidor de miniaturas (thumb.wikimedia.org) la versión estándar más grande por debajo del ancho original
(3840, 1920 o 1280 px; otros anchos tienen límite de peticiones). Los originales de upload.wikimedia.org solo se piden si la imagen es más estrecha.

Uso: python3 -I fetch_images.py ROOT_DEL_PROYECTO DIR_ORIGINALES
Escribe data/commons_meta.json y public/img/<nombre>.jpg (lado mayor 3840 px).
"""
import json, pathlib, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from commons_html import info, UA  # noqa: E402
from PIL import Image

Image.MAX_IMAGE_PIXELS = 400_000_000
root, orig_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); orig_dir.mkdir(parents=True, exist_ok=True)
wanted = json.loads((root / "data/images_wanted.json").read_text())
meta_path = root / "data/commons_meta.json"
meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
(root / "public/img").mkdir(parents=True, exist_ok=True)

def slug(name):
    s = re.sub(r"\.[A-Za-z]+$", "", name)
    s = urllib.parse.unquote(s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()[:70]

def download(url, dest):
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
                while chunk := r.read(1 << 16):
                    f.write(chunk)
            return True
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("retry-after") or 60) + 5  # se respeta la espera que pide Wikimedia
            if e.code == 429:
                print("   HTTP 429: se deja para una pasada posterior", flush=True); time.sleep(30); return False
            print(f"   HTTP {e.code}: esperando {wait}s", flush=True); time.sleep(wait)
        except Exception as e:  # noqa
            print("   error", e, flush=True); time.sleep(15)
    return False

STD = [3840, 1920, 1280, 960]  # anchos estándar: otros tamaños sufren límite de peticiones

def thumb_url(original, width):
    """https://upload.wikimedia.org/wikipedia/commons/a/ab/X.jpg → miniatura estándar de ese ancho."""
    path = urllib.parse.urlparse(original.replace("&amp;", "&")).path  # /wikipedia/commons/a/ab/X.jpg
    parts = path.split("/")
    name = parts[-1]
    return "https://thumb.wikimedia.org/" + "/".join(parts[1:3]) + "/thumb/" + "/".join(parts[3:]) + f"/{width}px-{name}"

for scene, name in wanted["priority"]:
    if True:
        key = slug(name)
        if (json.loads((root / "data/image_notes.json").read_text()).get(key) or {}).get("discard"):
            print("descartada", key, flush=True); continue
        m = meta.get(key)
        if not m or not m.get("license"):
            m = info("File:" + name); m["scene"] = scene; m["key"] = key
            meta[key] = m; meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        out = root / f"public/img/{key}.jpg"
        if out.exists() or m.get("missing") or not m.get("original"):
            print("ok" if out.exists() else "sin original", key, flush=True); continue
        size = m.get("size") or [0, 0]
        if size[0] * size[1] > 120_000_000:
            print("demasiado grande, se omite", key); continue
        dest = orig_dir / (key + pathlib.Path(urllib.parse.urlparse(m["original"]).path).suffix.lower())
        if not dest.exists():
            print("  esperando turno para", key, flush=True)
        w0 = size[0] or 0
        widths = [w for w in STD if w < w0]
        if not widths and not dest.exists():
            # demasiado pequeña para un plano vertical; el original además exige esperar al límite de upload
            print("demasiado pequeña, se omite", key, size, flush=True); continue
        url = thumb_url(m["original"], widths[0]) if widths else m["original"].replace("&amp;", "&").split("?")[0]
        m["descarga"] = f"miniatura de {widths[0]} px" if widths else "original"
        if not dest.exists() and not download(url, dest):
            print("FALLÓ", key, flush=True); continue
        im = Image.open(dest); im = im.convert("RGB"); im.thumbnail((3840, 3840), Image.LANCZOS)
        im.save(out, quality=88); print("descargada", key, im.size, m.get("license"), flush=True)
        meta[key] = m; meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        time.sleep(3)
print("hecho")
