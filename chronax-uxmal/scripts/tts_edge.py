"""Narración con la voz es-MX-DaliaNeural a través de Edge TTS.

Es la misma voz neuronal que ofrece Azure AI Speech, servida por el lector en voz
alta de Edge: no necesita clave, pero no admite SSML propio y entrega MP3 a 24 kHz.
Con una clave de Azure, usar scripts/tts_azure.py, que escribe los mismos archivos.

Uso: python scripts/tts_edge.py [--solo s1,s3] [--salida carpeta]
"""
import argparse
import asyncio
import json
import os
from pathlib import Path

import edge_tts

RAIZ = Path(__file__).resolve().parent.parent
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")


async def sintetiza(escena, cfg, salida):
    texto = escena["texto"]
    for palabra, lectura in cfg["lectura"].items():
        texto = texto.replace(palabra, lectura)
    voz = edge_tts.Communicate(texto, cfg["voz"], rate=escena.get("ritmo", cfg["ritmo"]),
                               pitch=cfg["tono"], boundary="WordBoundary", proxy=PROXY)
    marcas = []
    with open(salida / f"{escena['id']}.mp3", "wb") as f:
        async for trozo in voz.stream():
            if trozo["type"] == "audio":
                f.write(trozo["data"])
            elif trozo["type"] == "WordBoundary":
                ini = trozo["offset"] / 1e7
                marcas.append({"palabra": trozo["text"], "ini": round(ini, 3),
                               "fin": round(ini + trozo["duration"] / 1e7, 3)})
    (salida / f"{escena['id']}.palabras.json").write_text(
        json.dumps(marcas, ensure_ascii=False, indent=0), encoding="utf-8")
    print(escena["id"], len(marcas), "palabras, termina en", marcas[-1]["fin"], "s")


async def main():
    p = argparse.ArgumentParser()
    p.add_argument("--solo")
    p.add_argument("--salida", type=Path, default=RAIZ / "audio" / "narracion")
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((RAIZ / "guion" / "guion.json").read_text(encoding="utf-8"))
    solo = set(a.solo.split(",")) if a.solo else None
    for escena in cfg["escenas"]:
        if solo is None or escena["id"] in solo:
            await sintetiza(escena, cfg, a.salida)


asyncio.run(main())
