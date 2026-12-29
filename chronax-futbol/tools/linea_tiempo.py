"""Ajusta las escenas a la voz real y escribe src/data/timeline.json, los SRT y audio-src/narracion.wav."""
import json, pathlib, re, subprocess
import numpy as np, soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent.parent
G = json.loads((ROOT / "data/guion.json").read_text())
FPS, SR = 30, 48000
ENTRADA, ANTES, DESPUES, CIERRE = 0.55, 0.08, 0.32, 5.2   # silencios alrededor de la voz; cierre: marca y créditos (s)
PAUSA = 0.42                                             # las pausas del sintetizador entre oraciones se acortan a este valor (s)
MAX = 31                                                 # caracteres por línea de subtítulo
HL = {h.lower() for h in G["destacar"]}
limpia = lambda w: re.sub(r"[^\wáéíóúñü-]", "", w.lower())

def pcm(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)

def separa(tts):
    """El sintetizador a veces une dos palabras en una sola marca («2022 retomaron»): se reparten por número de letras."""
    sal = []
    for w in tts:
        ps = w["w"].split(); n = sum(len(p) + 1 for p in ps); a = w["s"]
        for p in ps: b = a + (w["e"] - w["s"]) * (len(p) + 1) / n; sal.append({"w": p, "s": a, "e": b}); a = b
    return sal

def alinear(tokens, tts):
    assert len(tokens) == len(tts), (len(tokens), len(tts))
    return [(t, w["s"], w["e"]) for t, w in zip(tokens, tts)]

def aprieta(a, tts):
    """Quita el silencio inicial y acorta las pausas largas; devuelve el audio y los tiempos corregidos."""
    cortes = [(0.0, max(0.0, tts[0]["s"] - 0.03))] + [(x["e"] + PAUSA * 0.55, y["s"] - PAUSA * 0.45) for x, y in zip(tts, tts[1:]) if y["s"] - x["e"] > PAUSA + 0.05]
    partes, ult = [], 0.0
    for c0, c1 in cortes: partes.append(a[int(ult * SR): int(c0 * SR)]); ult = c1
    partes.append(a[int(ult * SR): int((tts[-1]["e"] + 0.35) * SR)]); k = int(0.012 * SR); sal = partes[0].copy()
    for p in partes[1:]:                                  # fundido de 12 ms en cada unión
        p = p.copy()
        if len(sal) >= k and len(p) >= k: r = np.linspace(0, 1, k, dtype=np.float32); sal[-k:] *= 1 - r; p[:k] *= r
        sal = np.concatenate([sal, p])
    quita = lambda t: t - sum(c1 - c0 for c0, c1 in cortes if t >= c1 - 1e-6)
    return sal, [{"w": w["w"], "s": quita(w["s"]), "e": quita(w["e"])} for w in tts]

MANO, _k = {}, None                                      # división a mano: un bloque por línea de texto, « / » separa renglones
for l in (ROOT / "data/subtitulos.txt").read_text().splitlines():
    if re.fullmatch(r"s\d+", l.strip()): _k = l.strip(); MANO[_k] = []
    elif l.strip(): MANO[_k].append([x.split() for x in l.split(" / ")])

def bloques(e, ws):
    i, sal = 0, []
    for ls in MANO[e]:
        n = sum(map(len, ls)); assert [w["w"] for w in ws[i:i + n]] == sum(ls, []), (e, ls); assert max(len(" ".join(x)) for x in ls) <= MAX, ls
        sal.append((ws[i:i + n], [" ".join(x) for x in ls])); i += n
    assert i == len(ws), e
    return sal

escenas, subs, voz, t = [], [], [], 0.0
for k, e in enumerate(G["escenas"]):
    tts = separa(json.loads((ROOT / f"audio-src/narracion/{e['id']}.words.json").read_text()))
    audio, tts = aprieta(pcm(ROOT / f"audio-src/narracion/{e['id']}.mp3"), tts)
    ini = round(t * FPS) / FPS; v0 = ini + (ENTRADA if k == 0 else ANTES)
    ws = [{"w": w, "s": round(v0 + a, 3), "e": round(v0 + b, 3)} for w, a, b in alinear(e["texto"].split(), tts)]
    fin = round((ws[-1]["e"] + (DESPUES if k < len(G["escenas"]) - 1 else 0.25)) * FPS) / FPS
    escenas.append({"id": e["id"], "nombre": e["nombre"], "ini": ini, "fin": fin, "desde": round(ini * FPS), "cuadros": round((fin - ini) * FPS), "palabras": ws})
    for g, ls in bloques(e["id"], ws):
        subs.append({"s": g[0]["s"], "e": g[-1]["e"], "lineas": ls, "palabras": [{**w, "hl": limpia(w["w"]) in HL} for w in g]})
    voz.append((v0, audio)); t = fin
escenas.append({"id": "cierre", "nombre": "Cierre", "ini": t, "fin": round((t + CIERRE) * FPS) / FPS, "desde": round(t * FPS), "cuadros": round(CIERRE * FPS), "palabras": []})
total = escenas[-1]["fin"]
for a, b in zip(subs, subs[1:] + [{"s": subs[-1]["e"] + 1}]):
    a["e"] = round(min(b["s"] - 0.04, a["e"] + 0.5), 3)
(ROOT / "src/data/timeline.json").write_text(json.dumps({"fps": FPS, "duracion": total, "cuadros": round(total * FPS), "escenas": escenas, "subs": subs}, ensure_ascii=False, indent=1))
def ts(x):
    ms = round(x * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
(ROOT / "entregables/subtitulos/chronax-arqueologia-futbol.srt").write_text("\n".join(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n" + "\n".join(c["lineas"]) + "\n" for i, c in enumerate(subs, 1)))
(ROOT / "entregables/narracion").mkdir(parents=True, exist_ok=True)
buf = np.zeros(int((total + 1) * SR), np.float32)
for v0, a in voz:
    i = int(v0 * SR); buf[i:i + len(a)] += a
sf.write(ROOT / "audio-src/narracion.wav", buf[: int(total * SR)], SR, subtype="PCM_24")
print(f"total {total:.2f} s, {round(total * FPS)} cuadros, {len(subs)} subtítulos")
for e in escenas: print(e["id"], e["ini"], e["fin"], round(e["fin"] - e["ini"], 2))
for c in subs: print("  ", " / ".join(c["lineas"]))
