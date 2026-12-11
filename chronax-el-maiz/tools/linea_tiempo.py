"""Construye la línea de tiempo a partir de la narración real.

Lee tools/narracion.json y audio-src/narracion/*.words.json, coloca cada tramo de voz con sus pausas
y escribe:
  src/data/timeline.json   (escenas, tramos de voz, palabras y subtítulos en segundos)
  entregables/chronax-el-maiz.srt
Uso: python tools/linea_tiempo.py
"""
import json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
items = json.loads((ROOT / "tools" / "narracion.json").read_text())

LEAD_IN = 1.0            # oscuridad y grano iluminado antes de la primera palabra
GAPS = [1.1, 0.6, 0.65, 0.8, 0.85, 0.7, 0.8]  # pausa antes de s2..s8
OUTRO = 4.6               # identidad CHRONAX y referencia tras la última palabra
SCENE_LEAD = 0.5          # la imagen cambia un poco antes que la voz

# Palabras que se resaltan en amarillo maíz, por escena (índices sobre las palabras mostradas)
RESALTE = {
    "s1": ["Mesoamérica", "planta", "silvestre"],
    "s2": ["Balsas", "Guerrero", "teocintle", "generaciones", "maíz"],
    "s3": ["sedentarias", "agricultura", "complejas"],
    "s4": ["milpa", "frijol", "calabaza", "nixtamalización"],
    "s5": ["cosmovisión", "Popol", "Vuh", "amarillo", "blanco"],
    "s6": ["Centéotl", "Chicomecóatl", "Xilonen", "ciclo", "agrícola"],
    "s7": ["indígenas", "campesinas", "diversidad", "razas"],
    "s8": ["México", "cultivándose"],
}

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)

def strip(w):
    return re.sub(r"[^\wáéíóúüñÁÉÍÓÚÜÑ]", "", w)

narr, words, t = [], [], LEAD_IN
for k, it in enumerate(items):
    if k > 0:
        t += GAPS[k - 1]
    wj = json.loads((ROOT / "audio-src" / "narracion" / f"{it['id']}.words.json").read_text())
    shown = it["texto"].split()
    assert len(shown) == len(wj), (it["id"], len(shown), len(wj))
    first = wj[0]["t"]
    file_start = t - first
    s_end = file_start + wj[-1]["t"] + wj[-1]["d"]
    narr.append({"id": it["id"], "file": f"audio/narracion/{it['id']}.mp3", "fileStart": round(file_start, 3),
                 "speechStart": round(t, 3), "speechEnd": round(s_end, 3),
                 "fileDur": round(dur(ROOT / "audio-src" / "narracion" / f"{it['id']}.mp3"), 3)})
    hl = set(RESALTE.get(it["id"], []))
    for i, (w, sh) in enumerate(zip(wj, shown)):
        t0 = file_start + w["t"]
        t1 = t0 + max(w["d"], 0.08)
        words.append({"scene": it["id"], "i": i, "text": sh, "t0": round(t0, 3), "t1": round(t1, 3), "hl": strip(sh) in hl})
    t = s_end

total = t + OUTRO
total_frames = int(round(total * FPS))

# Escenas visuales
scenes = []
for k, n in enumerate(narr):
    start = 0.0 if k == 0 else n["speechStart"] - SCENE_LEAD
    scenes.append({"id": f"s{k + 1}", "from": round(start, 3)})
for k, s in enumerate(scenes):
    s["to"] = round(scenes[k + 1]["from"], 3) if k + 1 < len(scenes) else round(total, 3)

# Subtítulos: cortes escritos a mano en narracion.json ("|" separa subtítulos, "/" separa líneas)
cues = []
for it in items:
    ws = [w for w in words if w["scene"] == it["id"]]
    k = 0
    for cue_txt in it["subtitulos"].split("|"):
        lines = []
        for line_txt in cue_txt.split("/"):
            n = len(line_txt.split())
            lines.append(ws[k:k + n]); k += n
        assert all(len(" ".join(w["text"] for w in l)) <= 36 for l in lines), cue_txt
        flat = [w for l in lines for w in l]
        cues.append({"scene": it["id"], "t0": flat[0]["t0"], "t1": flat[-1]["t1"],
                     "lines": [[{"text": x["text"], "hl": x["hl"], "t0": x["t0"]} for x in l] for l in lines]})
    assert k == len(ws)
# extensión de cada subtítulo hasta el siguiente (sin solaparse) o +0.6 s
for k, c in enumerate(cues):
    nxt = cues[k + 1]["t0"] if k + 1 < len(cues) else c["t1"] + 0.6
    c["t1"] = round(min(c["t1"] + 0.6, nxt - 0.05), 3)
    assert len(c["lines"]) <= 2, c

data = {"fps": FPS, "totalSeconds": round(total, 3), "totalFrames": total_frames,
        "narration": narr, "scenes": scenes, "words": words, "cues": cues}
(ROOT / "src" / "data" / "timeline.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))

# SRT
def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
(ROOT / "entregables").mkdir(exist_ok=True)
srt = []
for k, c in enumerate(cues, 1):
    srt.append(f"{k}\n{ts(c['t0'])} --> {ts(c['t1'])}\n" + "\n".join(" ".join(w["text"] for w in l) for l in c["lines"]) + "\n")
(ROOT / "entregables" / "chronax-el-maiz.srt").write_text("\n".join(srt))

print(f"total {total:.2f} s = {total_frames} cuadros; {len(cues)} subtítulos")
for s in scenes:
    print(s["id"], s["from"], "→", s["to"], f"({s['to'] - s['from']:.2f} s)")
for c in cues:
    print(f"{c['t0']:6.2f}-{c['t1']:6.2f}", " / ".join(" ".join(w["text"] for w in l) for l in c["lines"]))
