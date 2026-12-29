"""Imágenes generadas para las escenas que no tienen fotografía posible (personas y laboratorios de 2050).

En pantalla llevan siempre el rótulo «Imagen generada». Modelo: FLUX.2 [klein] 4B, licencia Apache 2.0, en CPU.
Uso: python tools/genera.py RUTA_DEL_MODELO textos            guarda los textos codificados
     python tools/genera.py RUTA_DEL_MODELO imagenes [clave]   genera public/img/gen/<clave>_<semilla>.jpg
"""
import json, os, pathlib, sys, time
import torch
R = pathlib.Path(__file__).resolve().parent.parent; M = sys.argv[1]; G = json.loads((R / "data/generadas.json").read_text())["tomas"]
C = R / "cache/gen"; C.mkdir(parents=True, exist_ok=True); O = R / "public/img/gen"; O.mkdir(parents=True, exist_ok=True)
W, H = int(os.environ.get("ANCHO", 768)), int(os.environ.get("ALTO", 1360)); torch.set_num_threads(int(os.environ.get("HILOS", 4)))
from diffusers import Flux2KleinPipeline, AutoencoderKLFlux2, Flux2Transformer2DModel, FlowMatchEulerDiscreteScheduler
if sys.argv[2] == "textos":
    pipe = Flux2KleinPipeline.from_pretrained(M, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    for k, o in G.items():
        f = C / f"{k}.pt"
        if f.exists() and not os.environ.get("REHACE"): continue
        t = time.time()
        with torch.inference_mode(): e = pipe.encode_prompt(prompt=o["p"], device="cpu")[0]
        torch.save(e.clone(), f); print(k, tuple(e.shape), f"{time.time() - t:.1f}s", flush=True)
else:
    sel = sys.argv[3:] or list(G)
    tr = Flux2Transformer2DModel.from_pretrained(M, subfolder="transformer", torch_dtype=torch.bfloat16); vae = AutoencoderKLFlux2.from_pretrained(M, subfolder="vae", torch_dtype=torch.float32)
    base = Flux2KleinPipeline.from_pretrained(M, text_encoder=None, tokenizer=None, transformer=tr, vae=vae)
    for n in range(int(os.environ.get("VUELTAS", 1))):
        for k in sel:
            s = G[k]["sem"][n]; f = O / f"{k}_{s}.jpg"
            if f.exists(): continue
            t = time.time(); e = torch.load(C / f"{k}.pt")
            with torch.inference_mode(), torch.autocast("cpu", torch.bfloat16):
                im = base(prompt_embeds=e, width=W, height=H, num_inference_steps=4, generator=torch.Generator().manual_seed(s)).images[0]
            im.save(f, quality=96); print(k, s, f"{time.time() - t:.0f}s", flush=True)
