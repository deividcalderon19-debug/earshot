"""Transcribe a IPA los nombres propios de la narración para revisar cómo los pronuncia la voz.
Uso: python tools/revisa_pronunciacion.py MODELO.onnx VOCAB.json   (wav2vec2-lv-60-espeak-cv-ft en ONNX)"""
import json, pathlib, re, subprocess, sys
import numpy as np, onnxruntime as ort
R = pathlib.Path(__file__).resolve().parent.parent / "audio-src/narracion"
N = re.compile(r"^(olmecas?|cuicuilco|teotihuacan|oaxaca|albán|zapoteco|tikal|calakmul|palenque|jalisco|colima|nayarit|cacaxtla|xochicalco|tula|chichén|itzá|purépechas|pátzcuaro|tzintzuntzan|mitla|tenochtitlan|grijalva|tlaxcaltecas|totonacos|mexica|sahagún|chichimeca|chilpancingo|apatzingán|iturbide|ayutla|habsburgo|tuxtepec|cananea|huertista|huerta|vasconcelos|calles|cristera|tlatelolco|echeverría|xavier|napoleónica|yucatán)$", re.I)
v = json.load(open(sys.argv[2])); inv = {b: a for a, b in v.items()}; s = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"]); vistos = set()
for f in sorted(R.glob("*.words.json")):
    e = f.name.split(".")[0]; raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(R / f"{e}.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(raw, np.float32)
    for w in json.load(open(f)):
        n = re.sub(r"[^\wáéíóúñü]", "", w["w"]).lower()
        if not N.match(n) or n in vistos: continue
        vistos.add(n); a, b = int(max(0, w["t"] - .08) * 16000), int((w["t"] + w["d"] + .08) * 16000); y = x[a:b]; y = (y - y.mean()) / (y.std() + 1e-7)
        i = s.run(None, {s.get_inputs()[0].name: y[None]})[0][0].argmax(-1); print(f"{e} {n:14s}", " ".join(inv[int(k)] for j, k in enumerate(i) if k > 3 and (j == 0 or i[j - 1] != k)))
