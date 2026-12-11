"""Lee categorías y fichas de Wikimedia Commons desde el HTML público (sin la API).

  python3 -I commons_html.py cat OUT.json Category_Name [...]   -> archivos + miniaturas + subcategorías
  python3 -I commons_html.py info OUT.json File:Name.jpg [...]  -> autor, licencia, descripción, URL original
"""
import html, json, re, sys, time, urllib.error, urllib.parse, urllib.request

UA = "ChronaxReelResearch/1.0 (educational video research script)"
BASE = "https://commons.wikimedia.org/wiki/"

def fetch(url, binary=False):
    for i in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            time.sleep(0.8)
            return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            wait = int(e.headers.get("retry-after") or 8) + 1
            print(f"  HTTP {e.code} {url[-60:]}, esperando {wait}s", file=sys.stderr)
            time.sleep(wait)
        except Exception as e:  # noqa
            time.sleep(4 * (i + 1))
    return None

def text(s):
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s or "", flags=re.S)  # plantillas de autor incrustan CSS
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()

def category(name):
    page = fetch(BASE + urllib.parse.quote(name.replace(" ", "_"), safe=":_(),'-"))
    if page is None:
        return {"category": name, "missing": True, "files": [], "subcats": []}
    subcats = sorted(set(urllib.parse.unquote(m) for m in re.findall(r'href="/wiki/(Category:[^"#?]+)"', page.split('id="mw-pages"')[0].split('id="mw-subcategories"')[-1]) )) if 'id="mw-subcategories"' in page else []
    files = []
    for m in re.finditer(r'<a href="/wiki/(File:[^"]+)" class="mw-file-description"[^>]*>\s*<img[^>]*src="([^"]+)"', page):
        files.append({"file": urllib.parse.unquote(m.group(1)), "thumb": "https:" + m.group(2) if m.group(2).startswith("//") else m.group(2)})
    return {"category": name, "files": files, "subcats": subcats}

def info(fname):
    page = fetch(BASE + urllib.parse.quote(fname.replace(" ", "_"), safe=":_(),'-"))
    if page is None:
        return {"file": fname, "missing": True}
    orig = re.search(r'<div class="fullMedia">.*?<a href="([^"]+)"', page, re.S)
    page = page.replace("&#95;", "_")
    lic = [text(x) for x in re.findall(r'<span class="licensetpl_short"[^>]*>(.*?)</span>', page, re.S)]
    aut = re.search(r'id="fileinfotpl_aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    desc = re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    date = re.search(r'id="fileinfotpl_date"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    src = re.search(r'id="fileinfotpl_src"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    size = re.search(r'\(([\d,\.]+) × ([\d,\.]+) pixels', page)
    return {
        "file": fname, "page": BASE + fname.replace(" ", "_"),
        "original": html.unescape(("https:" + orig.group(1)) if orig.group(1).startswith("//") else orig.group(1)).split("?")[0] if orig else None,
        "license": sorted(set(lic)), "author": text(aut.group(1))[:200] if aut else None,
        "date": text(date.group(1))[:80] if date else None, "source": text(src.group(1))[:200] if src else None,
        "description": text(desc.group(1))[:400] if desc else None,
        "size": [int(re.sub(r"[,\.]", "", size.group(1))), int(re.sub(r"[,\.]", "", size.group(2)))] if size else None,
    }

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    res = []
    for arg in sys.argv[3:]:
        r = category(arg) if mode == "cat" else info(arg)
        res.append(r)
        if mode == "cat":
            print(f"{arg}: {len(r['files'])} archivos; subcats: {r['subcats']}")
        else:
            print(r["file"], r.get("license"), (r.get("author") or "")[:60], r.get("size"))
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
