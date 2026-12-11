"""Genera la narración por escena con Edge TTS y guarda los tiempos de cada palabra.

Uso: python3 tools/tts.py [voz] [rate]
Salida: build/tts/<id>.mp3 y build/tts/<id>.words.json
"""
import asyncio, json, os, pathlib, re, sys
import certifi

# El tráfico sale por un proxy que re-termina TLS: edge-tts usa el bundle de certifi.
_CA = os.environ.get("TTS_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
if os.path.exists(_CA):
    certifi.where = lambda: _CA
import edge_tts

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = json.loads((ROOT / "data/script.json").read_text())
OUT = ROOT / "build/tts"
OUT.mkdir(parents=True, exist_ok=True)

def tts_text(text):
    for word, spoken in SCRIPT["pronunciation"].items():
        text = re.sub(rf"\b{word}\b", spoken, text)
    return text

async def synth(scene, voice, rate, pitch):
    comm = edge_tts.Communicate(tts_text(scene["narration"]), voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            words.append({"text": chunk["text"], "start": chunk["offset"] / 1e7, "end": (chunk["offset"] + chunk["duration"]) / 1e7})
    (OUT / f"{scene['id']}.mp3").write_bytes(bytes(audio))
    # Devuelve a cada palabra la grafía del guion (la pronunciación puede ir respelada)
    display = re.findall(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+", scene["narration"])
    if len(display) == len(words):
        for w, d in zip(words, display):
            w["display"] = d
    else:
        print(f"  aviso: {scene['id']} {len(display)} palabras en guion, {len(words)} en TTS")
    (OUT / f"{scene['id']}.words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
    print(scene["id"], f"{words[-1]['end']:.2f}s", len(words), "palabras")

async def main():
    voice = sys.argv[1] if len(sys.argv) > 1 else SCRIPT["voice"]
    rate = sys.argv[2] if len(sys.argv) > 2 else SCRIPT["rate"]
    pitch = SCRIPT.get("pitch", "+0Hz")
    for s in SCRIPT["scenes"]:
        await synth(s, voice, rate, pitch)

asyncio.run(main())
