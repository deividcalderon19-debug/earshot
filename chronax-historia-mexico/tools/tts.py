"""Genera la narración con Edge TTS (es-MX-DaliaNeural) y guarda las marcas de tiempo por palabra.

Uso: python tools/tts.py [rate] [pitch]
Salida: audio-src/narracion/<id>.mp3 y <id>.words.json
"""
import asyncio, json, os, ssl, sys
from pathlib import Path
import edge_tts.communicate as ec

# El proxy del entorno re-firma TLS: se confía en su CA si existe.
CA = "/root/.ccr/ca-bundle.crt"
if os.path.exists(CA):
    ec.SSL_CTX = ssl.create_default_context(cafile=CA)
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
VOICE = "es-MX-DaliaNeural"

async def one(item, rate, pitch):
    out = ROOT / "audio-src" / "narracion"
    c = edge_tts.Communicate(item.get("tts", item["texto"]), VOICE, rate=item.get("rate", rate), pitch=pitch,
                             boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY"))
    words = []
    with open(out / f"{item['id']}.mp3", "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"t": round(ch["offset"] / 1e7, 3), "d": round(ch["duration"] / 1e7, 3), "w": ch["text"]})
    (out / f"{item['id']}.words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0))
    return item["id"], words

async def main():
    rate = sys.argv[1] if len(sys.argv) > 1 else "-3%"
    pitch = sys.argv[2] if len(sys.argv) > 2 else "-2Hz"
    items = json.loads((ROOT / "tools" / "narracion.json").read_text())
    sem = asyncio.Semaphore(4)

    async def con_limite(it):
        async with sem:
            return await one(it, rate, pitch)

    for i, w in await asyncio.gather(*map(con_limite, items)):
        speech = w[-1]["t"] + w[-1]["d"] - w[0]["t"]
        print(f"{i}: {len(w)} palabras, {speech:.2f} s de habla, {len(w) / speech * 60:.0f} ppm")

if __name__ == "__main__":
    asyncio.run(main())
