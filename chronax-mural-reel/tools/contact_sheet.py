"""Descarga miniaturas de categorías de Commons y arma hojas de contacto numeradas.

Uso: python3 -I contact_sheet.py OUTDIR cats1.json [cats2.json ...]
"""
import json, re, sys, time, urllib.request, pathlib, io
from PIL import Image, ImageDraw

UA = "ChronaxReelResearch/1.0 (educational video research script)"
out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True)
index = {}
for path in sys.argv[2:]:
    for cat in json.load(open(path)):
        files = [f for f in cat["files"] if re.search(r"\.(jpe?g|png|tiff?)$", f["file"], re.I)]
        if not files:
            continue
        slug = re.sub(r"[^A-Za-z0-9]+", "_", cat["category"].split(":", 1)[1])[:60]
        cells = []
        for i, f in enumerate(files[:60]):
            url = re.sub(r"/\d+px-", "/330px-", f["thumb"])
            for attempt in range(4):
                try:
                    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40).read()
                    im = Image.open(io.BytesIO(data)).convert("RGB"); im.thumbnail((300, 300))
                    cells.append((i, im)); break
                except Exception as e:
                    time.sleep(3 * (attempt + 1))
            time.sleep(0.25)
            index[f"{slug}#{i}"] = f["file"]
        cols = 6; rows = (len(cells) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 310, rows * 320), (30, 30, 30)); d = ImageDraw.Draw(sheet)
        for k, (i, im) in enumerate(cells):
            x, y = (k % cols) * 310 + 5, (k // cols) * 320 + 18
            sheet.paste(im, (x, y)); d.text((x, y - 15), str(i), fill=(255, 220, 0))
        sheet.save(out / f"{slug}.jpg", quality=80)
        print(slug, len(cells))
json.dump(index, open(out / "index.json", "w"), ensure_ascii=False, indent=1)
