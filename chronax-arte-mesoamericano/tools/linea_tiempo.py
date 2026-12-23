"""Ajusta las escenas a la voz real y escribe src/data/timeline.json, los SRT y audio-src/narracion.wav."""
import json, pathlib, re, subprocess
import numpy as np, soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent.parent
G = json.loads((ROOT / "data/guion.json").read_text())
FPS, SR = 30, 48000
ENTRADA, ANTES, DESPUES, CIERRE = 0.9, 0.28, 0.34, 4.6   # silencios alrededor de la voz y tarjeta final (s)
MAX = 29                                                 # caracteres por línea de subtítulo
HL = {h.lower() for h in G["destacar"]}
FUNC = set("a al de del el la las los lo un una y e o en con por que su sus se sin como para sobre cuyos aunque".split())
UNIR = {tuple(x.lower().split()) for x in G["unir"]}      # pares que no deben separarse
limpia = lambda w: re.sub(r"[^\wáéíóúñü-]", "", w.lower())

def pcm(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)

def alinear(tokens, tts):
    """Un token del guion puede sonar como dos palabras (Mixteca-Puebla)."""
    out, k = [], 0
    for t in tokens:
        n = 2 if limpia(t) == "mixteca-puebla" else 1
        out.append((t, tts[k]["s"], tts[k + n - 1]["e"])); k += n
    assert k == len(tts), (k, len(tts))
    return out

def lineas(ws):
    txt = " ".join(ws)
    if len(txt) <= MAX: return [txt]
    op = []
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:])
        op.append((max(len(a), len(b)) + (12 if limpia(ws[i - 1]) in FUNC else 0) + (15 if (limpia(ws[i - 1]), limpia(ws[i])) in UNIR else 0), [a, b]))
    return min(op, key=lambda x: x[0])[1]

def bloques(ws):
    """Programación dinámica: corta donde hay puntuación o pausa y evita terminar en palabra funcional."""
    n = len(ws); INF = 1e9; best = [INF] * (n + 1); prev = [0] * (n + 1); best[0] = 0
    for j in range(1, n + 1):
        for i in range(max(0, j - 9), j):
            grupo = [w["w"] for w in ws[i:j]]; L = lineas(grupo)
            if max(map(len, L)) > MAX or len(L) > 2: continue
            largo = len(" ".join(grupo)); c = (largo - 40) ** 2 / 60
            fin = ws[j - 1]["w"]
            if not re.search(r"[.,;:?!]$", fin): c += 7
            if limpia(fin) in FUNC: c += 30
            if any(re.search(r"[.?!]$", w) for w in grupo[:-1]): c += 60
            if j < n and (limpia(fin), limpia(ws[j]["w"])) in UNIR: c += 80
            comas = [k for k, w in enumerate(grupo[:-1]) if w.endswith(",")]
            if comas and len(grupo) - 1 - comas[-1] <= 2 and not re.search(r"[.,;:?!]$", fin): c += 25
            if best[i] + c < best[j]: best[j], prev[j] = best[i] + c, i
    cortes, j = [], n
    while j > 0: cortes.append((prev[j], j)); j = prev[j]
    return [ws[a:b] for a, b in reversed(cortes)]

escenas, subs, voz, t = [], [], [], 0.0
for k, e in enumerate(G["escenas"]):
    tts = json.loads((ROOT / f"audio-src/narracion/{e['id']}.words.json").read_text())
    ini = round(t * FPS) / FPS; v0 = ini + (ENTRADA if k == 0 else ANTES)
    ws = [{"w": w, "s": round(v0 + a, 3), "e": round(v0 + b, 3)} for w, a, b in alinear(e["texto"].split(), tts)]
    fin = round((ws[-1]["e"] + (DESPUES if k < len(G["escenas"]) - 1 else 0.5)) * FPS) / FPS
    escenas.append({"id": e["id"], "nombre": e["nombre"], "ini": ini, "fin": fin, "desde": round(ini * FPS), "cuadros": round((fin - ini) * FPS), "palabras": ws})
    for g in bloques(ws):
        subs.append({"s": g[0]["s"], "e": g[-1]["e"], "lineas": lineas([w["w"] for w in g]), "palabras": [{**w, "hl": limpia(w["w"]) in HL} for w in g]})
    voz.append((v0, ROOT / f"audio-src/narracion/{e['id']}.mp3")); t = fin
escenas.append({"id": "cierre", "nombre": "Cierre", "ini": t, "fin": round((t + CIERRE) * FPS) / FPS, "desde": round(t * FPS), "cuadros": round(CIERRE * FPS), "palabras": []})
total = escenas[-1]["fin"]
for a, b in zip(subs, subs[1:] + [{"s": subs[-1]["e"] + 1}]):
    a["e"] = round(min(b["s"] - 0.04, a["e"] + 0.5), 3)
(ROOT / "src/data/timeline.json").write_text(json.dumps({"fps": FPS, "duracion": total, "cuadros": round(total * FPS), "escenas": escenas, "subs": subs}, ensure_ascii=False, indent=1))
def ts(x):
    ms = round(x * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
(ROOT / "entregables/chronax-arte-mesoamericano.srt").write_text("\n".join(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n" + "\n".join(c["lineas"]) + "\n" for i, c in enumerate(subs, 1)))
buf = np.zeros(int((total + 1) * SR), np.float32)
for v0, p in voz:
    a = pcm(p); i = int(v0 * SR); buf[i:i + len(a)] += a
sf.write(ROOT / "audio-src/narracion.wav", buf[: int(total * SR)], SR, subtype="PCM_24")
print(f"total {total:.2f} s, {round(total * FPS)} cuadros, {len(subs)} subtítulos")
for e in escenas: print(e["id"], e["ini"], e["fin"], round(e["fin"] - e["ini"], 2))
for c in subs: print("  ", " / ".join(c["lineas"]))
