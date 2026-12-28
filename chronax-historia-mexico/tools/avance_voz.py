"""Avance vertical para TikTok e Instagram: narración (Edge TTS, misma voz del documental) y línea de tiempo.
En tools/avance.json, «|» separa subtítulos, «/» parte la línea y «*» marca las palabras resaltadas.
Uso: python tools/avance_voz.py [--rehacer]   → audio-src/narracion/av*.mp3, src/data/avance.json, entregables/avance/*.srt"""
import asyncio, json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; N = R / "audio-src/narracion"; FPS = 30; ENTRA = .12
L = json.loads((R / "tools/avance.json").read_text()); fichas = lambda t: [x for x in t.split() if x not in "|/"]
for it in L: it["limpio"] = " ".join(x.lstrip("*") for x in fichas(it["texto"]))
faltan = [it for it in L if "--rehacer" in sys.argv or not (N / f"{it['id']}.words.json").exists()]
if faltan:
    from tts import one
    async def voz(): await asyncio.gather(*(one(dict(id=i["id"], texto=i["limpio"]), "-3%", "-2Hz") for i in faltan))
    asyncio.run(voz())
t, lineas, palabras, cues = ENTRA, [], [], []
for it in L:
    W = []
    for w in json.loads((N / f"{it['id']}.words.json").read_text()):  # el servicio agrupa a veces varias palabras: se reparte el tiempo
        p = w["w"].split(); u = w["t"]
        for x in p: W.append((u, w["d"] / len(p))); u += w["d"] / len(p)
    F = fichas(it["texto"]); assert len(F) == len(W), (it["id"], len(F), len(W)); base = t - W[0][0]; k = 0; mios = []
    for c in it["texto"].split("|"):
        q = []
        for l in c.split("/"):
            fila = []
            for x in l.split(): a, d = W[k]; k += 1; fila.append(dict(text=x.lstrip("*"), hl=x[0] == "*", t0=round(base + a, 3), t1=round(base + a + d, 3))); mios.append(fila[-1])
            q.append(fila)
        cues.append(dict(linea=it["id"], t0=q[0][0]["t0"], t1=q[-1][-1]["t1"], lines=q))
    fin = mios[-1]["t1"]; lineas.append(dict(id=it["id"], desde=round(base, 3), t0=mios[0]["t0"], t1=fin)); palabras += [dict(linea=it["id"], **w) for w in mios]; t = fin + it["pausa"]
for a, b in zip(cues, cues[1:] + [dict(t0=t)]): a["t1"] = round(min(a["t1"] + .35, b["t0"] - .03), 3)
total = round(t * FPS); (R / "src/data/avance.json").write_text(json.dumps(dict(fps=FPS, total=total, lineas=lineas, palabras=palabras, cues=cues), ensure_ascii=False, indent=0))
ts = lambda x: f"00:00:{int(x):02d},{int(round(x % 1 * 1000)) % 1000:03d}"; D = R / "entregables/avance"; D.mkdir(parents=True, exist_ok=True)
(D / "avance.srt").write_text("\n".join(f"{k}\n{ts(c['t0'])} --> {ts(c['t1'])}\n" + "\n".join(" ".join(w["text"] for w in l) for l in c["lines"]) + "\n" for k, c in enumerate(cues, 1)))
print(f"{total / FPS:.2f} s"); [print(f"{l['id']} {l['t0']:.2f}-{l['t1']:.2f}", " ".join(f"{w['text']}@{w['t0']:.2f}" for w in palabras if w["linea"] == l["id"])) for l in lineas]
