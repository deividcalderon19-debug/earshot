"""Narración con Microsoft Azure AI Speech, voz es-MX-DaliaNeural, SSML con pausas y pronunciación en AFI.

Escribe audio/narracion/sN.wav (48 kHz, 16 bits) y sN.palabras.json. Después:
    python scripts/narracion.py --sin-correccion

Requiere una clave propia de Azure en variables de entorno, nunca en el código:
    AZURE_SPEECH_KEY, AZURE_SPEECH_REGION (por ejemplo eastus)
    pip install azure-cognitiveservices-speech

Con --solo-ssml no llama al servicio: guarda guion/narracion.ssml para revisarlo o pegarlo en Speech Studio.
"""
import argparse, json, os, re
from pathlib import Path
from xml.sax.saxutils import escape

R = Path(__file__).resolve().parent.parent; N = R / "audio" / "narracion"; CFG = json.loads((R / "guion" / "guion.json").read_text(encoding="utf-8"))
PAUSA = {".": 620, "?": 680, ",": 120}


def cuerpo(texto):
    """Convierte el guion en SSML: pronunciación de las voces mayas y pausas medidas tras cada signo."""
    o = []
    for p in texto.split():
        m = re.fullmatch(r"([¿]?)(.+?)([.,?:]?)", p); pre, w, fin = m.groups(); k = next((c for c in CFG["ipa"] if c.lower() == w.lower()), None)
        o.append(pre + (f'<phoneme alphabet="ipa" ph="{CFG["ipa"][k]}">{escape(w)}</phoneme>' if k else escape(w)) + fin + (f'<break time="{PAUSA[fin]}ms"/>' if fin in PAUSA else ""))
    return re.sub(r'<break time="\d+ms"/>$', "", " ".join(o))


def ssml(texto): return f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="es-MX"><voice name="{CFG["voz"]}"><prosody rate="{CFG["ritmo"]}" pitch="{CFG["tono"]}">{cuerpo(texto)}</prosody></voice></speak>'


def sintetiza(e):
    import azure.cognitiveservices.speech as sp
    c = sp.SpeechConfig(subscription=os.environ["AZURE_SPEECH_KEY"], region=os.environ["AZURE_SPEECH_REGION"]); c.set_speech_synthesis_output_format(sp.SpeechSynthesisOutputFormat.Riff48Khz16BitMonoPcm); s = sp.SpeechSynthesizer(speech_config=c, audio_config=None); M = []
    s.synthesis_word_boundary.connect(lambda v: M.append(dict(palabra=v.text, ini=round(v.audio_offset / 1e7, 3), fin=round(v.audio_offset / 1e7 + v.duration.total_seconds(), 3))) if v.boundary_type == sp.SpeechSynthesisBoundaryType.Word else None)
    r = s.speak_ssml_async(ssml(e["texto"])).get()
    if r.reason != sp.ResultReason.SynthesizingAudioCompleted: raise SystemExit(f"{e['id']}: {r.cancellation_details.reason} {r.cancellation_details.error_details}")
    (N / f"{e['id']}.wav").write_bytes(r.audio_data); (N / f"{e['id']}.palabras.json").write_text(json.dumps(M, ensure_ascii=False, indent=0), encoding="utf-8"); print(e["id"], len(M), "palabras")


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--solo-ssml", action="store_true"); a = p.parse_args()
    (R / "guion" / "narracion.ssml").write_text("\n\n".join(f"<!-- {e['id']}: {e['titulo']} -->\n{ssml(e['texto'])}" for e in CFG["escenas"]) + "\n", encoding="utf-8")
    if not a.solo_ssml: N.mkdir(parents=True, exist_ok=True); [sintetiza(e) for e in CFG["escenas"]]
