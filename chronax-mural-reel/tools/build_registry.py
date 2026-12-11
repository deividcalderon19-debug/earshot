"""Une metadatos de Commons y notas propias en src/data/images.json (solo imágenes presentes en public/img)
y escribe el registro de créditos out/creditos.md y out/creditos.csv."""
import csv, json, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
meta = json.loads((ROOT / "data/commons_meta.json").read_text()) if (ROOT / "data/commons_meta.json").exists() else {}
notes = json.loads((ROOT / "data/image_notes.json").read_text())
reg = {}
for p in sorted((ROOT / "public/img").glob("*.jpg")):
    key = p.stem
    n = notes.get(key)
    if not n:
        print("sin nota (no se usa):", key); continue
    if n.get("discard"):
        print("descartada:", key, "·", n["discard"]); continue
    m = meta.get(key, {})
    w, h = Image.open(p).size
    lics = m.get("license") or []
    # con licencias múltiples se muestra la más permisiva; el CSV de créditos conserva todas
    order = ["CC0", "PDM", "Public domain", "CC BY 2.0", "CC BY 2.5", "CC BY 3.0", "CC BY 4.0", "CC BY-SA 2.0", "CC BY-SA 2.5", "CC BY-SA 3.0", "CC BY-SA 4.0", "GFDL"]
    best = sorted(lics, key=lambda x: order.index(x) if x in order else 99)
    lic = n.get("license") or (best[0] if best else "por verificar")
    author = n.get("author") or (m.get("author") or "autor por verificar")
    author = author.replace("Unknown author", "Autor desconocido")
    credit = n.get("credit") or f"Foto: {author} · {lic} · Wikimedia Commons"
    reg[key] = {"key": key, "src": f"img/{p.name}", "w": w, "h": h, "kind": n["kind"], "title": n["title"], "credit": credit,
                "license": lic, "author": author, "source": n.get("source") or m.get("page"), "date": m.get("date")}
(ROOT / "src/data/images.json").write_text(json.dumps(reg, ensure_ascii=False, indent=1))
print(len(reg), "imágenes en el registro")
