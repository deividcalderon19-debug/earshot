"""Genera la narración por escena con Edge TTS (es-MX-DaliaNeural) y los tiempos de cada palabra.

Uso: python3 tools/tts.py [rate]      Salida: audio-src/narracion/<id>.mp3 y <id>.words.json
"""
import asyncio, json, os, pathlib, sys
import certifi
CA = "/root/.ccr/ca-bundle.crt"          # el proxy del entorno re-termina TLS: se confía en su CA si existe
if os.path.exists(CA):
    certifi.where = lambda: CA
import edge_tts

ROOT = pathlib.Path(__file__).resolve().parent.parent
G = json.loads((ROOT / "data/guion.json").read_text())
OUT = ROOT / "audio-src/narracion"; OUT.mkdir(parents=True, exist_ok=True)

def hablado(t):
    for a, b in G["pronunciacion"].items(): t = t.replace(a, b)
    return t

async def una(e, rate):
    c = edge_tts.Communicate(hablado(e["texto"]), voice=G["voz"], rate=rate, pitch=G["pitch"], boundary="WordBoundary")
    audio, w = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary": w.append({"w": ch["text"], "s": ch["offset"] / 1e7, "e": (ch["offset"] + ch["duration"]) / 1e7})
    (OUT / f"{e['id']}.mp3").write_bytes(bytes(audio)); (OUT / f"{e['id']}.words.json").write_text(json.dumps(w, ensure_ascii=False, indent=0))
    return e["id"], len(w), len(e["texto"].split()), w[-1]["e"]

async def main():
    rate = sys.argv[1] if len(sys.argv) > 1 else G["rate"]
    r = await asyncio.gather(*[una(e, rate) for e in G["escenas"]])
    for x in r: print(*x)
    print("voz total", round(sum(x[3] for x in r), 1))
asyncio.run(main())
