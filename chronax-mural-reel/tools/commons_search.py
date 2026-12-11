"""Lista archivos de categorías o búsquedas de Wikimedia Commons con licencia y autor.

Uso: python3 -I commons_search.py OUT.json "Category:Bonampak" "search:Bonampak mural" ...
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "ChronaxReelResearch/1.0 (educational video research script)"

def get(params):
    params = {**params, "format": "json", "formatversion": "2"}
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    for i in range(8):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.load(r)
            time.sleep(1.5)
            return data
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("retry-after") or 10) + 2
            print(f"  HTTP {e.code}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
        except Exception as e:  # noqa
            time.sleep(5 * (i + 1))
    raise RuntimeError("API failed")

def strip(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()

def query(spec):
    base = {"action": "query", "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": "360"}
    if spec.startswith("search:"):
        base.update({"generator": "search", "gsrsearch": spec[7:] + " filetype:bitmap", "gsrnamespace": "6", "gsrlimit": "50"})
    else:
        base.update({"generator": "categorymembers", "gcmtitle": spec, "gcmtype": "file", "gcmlimit": "200"})
    data = get(base)
    out = []
    for p in data.get("query", {}).get("pages", []):
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        out.append({
            "title": p["title"], "w": ii.get("width"), "h": ii.get("height"), "mime": ii.get("mime"),
            "url": ii.get("url"), "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
            "license": strip(md.get("LicenseShortName", {}).get("value")),
            "artist": strip(md.get("Artist", {}).get("value")),
            "credit": strip(md.get("Credit", {}).get("value"))[:200],
            "desc": strip(md.get("ImageDescription", {}).get("value"))[:300],
            "spec": spec,
        })
    return out

def subcats(cat):
    d = get({"action": "query", "list": "categorymembers", "cmtitle": cat, "cmtype": "subcat", "cmlimit": "100"})
    return [m["title"] for m in d.get("query", {}).get("categorymembers", [])]

if __name__ == "__main__":
    out_path = sys.argv[1]
    results = []
    for spec in sys.argv[2:]:
        if spec.startswith("subcats:"):
            print(spec, "->", subcats(spec[8:]))
            continue
        r = query(spec)
        print(f"{spec}: {len(r)} files")
        results += r
    json.dump(results, open(out_path, "w"), ensure_ascii=False, indent=1)
