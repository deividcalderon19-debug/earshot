"""Ajusta las escenas a la duración real de la voz y escribe:
  src/data/timeline.json   (escenas, palabras y subtítulos para Remotion)
  out/chronax-pintura-mural.srt
  public/audio/narracion.wav  (+ out/narracion.mp3)
"""
import json, pathlib, re, subprocess
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = json.loads((ROOT / "data/script.json").read_text())
FPS, SR = 30, 48000
FIRST_LEAD, LEAD, TAIL, OUTRO = 0.8, 0.30, 0.32, 4.6
MAX_LINE, MAX_CUE_WORDS = 30, 11
HL = [h.lower() for h in SCRIPT["highlight"]]

def decode(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)

FUNCTION = {"a", "al", "de", "del", "el", "la", "las", "los", "lo", "un", "una", "y", "e", "o", "en", "con", "por", "que", "su", "sus", "se", "sin", "como"}

def is_function(w):
    return re.sub(r"[^\wáéíóúñü]", "", w.lower()) in FUNCTION and not re.search(r"[,.;:]$", w)

def wrap(words):
    """Parte una frase en un máximo de dos líneas equilibradas."""
    text = " ".join(words)
    if len(text) <= MAX_LINE:
        return [text]
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        # una línea no debe terminar en artículo, preposición o conjunción
        score = max(len(a), len(b)) + (14 if is_function(words[i - 1]) else 0)
        if best is None or score < best[0]:
            best = (score, [a, b])
    return best[1]

def cues_for(words):
    """Agrupa palabras en subtítulos: corta en puntuación y respeta dos líneas de ~30 caracteres."""
    cues, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = " ".join(x["word"] for x in cur)
        nxt = words[i + 1]["word"] if i + 1 < len(words) else None
        strong = re.search(r"[.;:]$", w["word"]) is not None
        soft = w["word"].endswith(",") and len(text) > 22
        too_long = nxt is not None and len(text) + 1 + len(nxt) > 2 * MAX_LINE - 4
        # evita dejar una o dos palabras sueltas al final de la frase
        rest = []
        for x in words[i + 1:]:
            rest.append(x["word"])
            if re.search(r"[.;:,]$", x["word"]):
                break
        tail_ok = 0 < len(rest) <= 2 and len(text) + 1 + len(" ".join(rest)) <= 2 * MAX_LINE + 2 and re.search(r"[.;:]$", rest[-1])
        if tail_ok and not strong:
            too_long = False
        if nxt is None or strong or soft or too_long or (len(cur) >= MAX_CUE_WORDS and not tail_ok):
            carry = []
            # un subtítulo no termina en palabra funcional: pasa al siguiente
            while nxt is not None and not strong and len(cur) > 2 and is_function(cur[-1]["word"]):
                carry.insert(0, cur.pop())
            cues.append(cur); cur = carry
    # si una frase termina en un subtítulo de una o dos palabras, se reparte con el anterior
    def txt(c):
        return " ".join(x["word"] for x in c)
    for k in range(1, len(cues)):
        a, b = cues[k - 1], cues[k]
        if len(b) <= 2 and re.search(r"[.;:]$", b[-1]["word"]) and not re.search(r"[.;:,]$", a[-1]["word"]):
            while len(a) > 2 and len(txt(b)) < len(txt(a)) - 4:
                b.insert(0, a.pop())
            while len(a) > 2 and is_function(a[-1]["word"]):
                b.insert(0, a.pop())
    return cues

scenes, t, voice_track = [], 0.0, []
for k, sc in enumerate(SCRIPT["scenes"]):
    tts = json.loads((ROOT / f"build/tts/{sc['id']}.words.json").read_text())
    tokens = sc["narration"].split()  # con puntuación, para los subtítulos
    assert len(tokens) == len(tts), (sc["id"], len(tokens), len(tts))
    start = round(t * FPS) / FPS
    vstart = start + (FIRST_LEAD if k == 0 else LEAD)
    words = [{"word": tok, "start": round(vstart + w["start"], 3), "end": round(vstart + w["end"], 3)} for tok, w in zip(tokens, tts)]
    vend = words[-1]["end"]
    end = vend + TAIL if k < len(SCRIPT["scenes"]) - 1 else vend + 0.7
    end = round(end * FPS) / FPS
    scenes.append({"id": sc["id"], "name": sc["name"], "start": start, "end": end, "voiceStart": vstart, "voiceEnd": vend,
                   "from": round(start * FPS), "durationInFrames": round((end - start) * FPS), "onScreen": sc["onScreen"], "words": words})
    voice_track.append((vstart, ROOT / f"build/tts/{sc['id']}.mp3"))
    t = end

outro_start = t
total = outro_start + OUTRO
scenes.append({"id": "outro", "name": "Identidad Chronax y referencia", "start": outro_start, "end": total,
               "from": round(outro_start * FPS), "durationInFrames": round(OUTRO * FPS), "onScreen": [], "words": []})

subs = []
for sc in scenes:
    for group in cues_for(sc["words"]) if sc["words"] else []:
        clean = [g["word"] for g in group]
        subs.append({"start": group[0]["start"], "end": group[-1]["end"], "lines": wrap(clean),
                     "words": [{"w": g["word"], "s": g["start"], "e": g["end"],
                                "hl": any(h in re.sub(r"[^\wáéíóúñü ]", "", " ".join(clean).lower()) and re.sub(r"[^\wáéíóúñü]", "", g["word"].lower()) in h.split() for h in HL)} for g in group]})
# Cada subtítulo dura hasta que empieza el siguiente (máx. 0.6 s de cola) y al menos 1 s
for i, c in enumerate(subs):
    nxt = subs[i + 1]["start"] if i + 1 < len(subs) else c["end"] + 0.6
    c["end"] = round(max(min(nxt - 0.04, c["end"] + 0.6), min(c["start"] + 1.0, nxt - 0.04)), 3)

timeline = {"fps": FPS, "width": 1080, "height": 1920, "durationInFrames": round(total * FPS), "duration": round(total, 3),
            "scenes": scenes, "subtitles": subs}
(ROOT / "src/data").mkdir(parents=True, exist_ok=True)
(ROOT / "src/data/timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))

def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
(ROOT / "out").mkdir(exist_ok=True)
srt = "\n".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n" + "\n".join(c["lines"]) + "\n" for i, c in enumerate(subs, 1))
(ROOT / "out/chronax-pintura-mural.srt").write_text(srt, encoding="utf-8")

buf = np.zeros(int((total + 1) * SR), np.float32)
for vstart, mp3 in voice_track:
    a = decode(mp3); i = int(round(vstart * SR)); buf[i:i + len(a)] += a
buf = buf[: int(total * SR)]
import soundfile as sf
(ROOT / "public/audio").mkdir(parents=True, exist_ok=True)
sf.write(ROOT / "public/audio/narracion.wav", buf, SR, subtype="PCM_24")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ROOT / "public/audio/narracion.wav"), "-c:a", "libmp3lame", "-b:a", "192k",
                str(ROOT / "out/narracion.mp3")], check=True)
print(f"duración total {total:.2f} s = {timeline['durationInFrames']} cuadros; {len(subs)} subtítulos")
for s in scenes:
    print(f"  {s['id']:6s} {s['start']:7.2f} → {s['end']:7.2f}  ({s['end'] - s['start']:.2f} s)")
