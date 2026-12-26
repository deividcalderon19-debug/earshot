"""Biblioteca de sonidos del reel, generada con earshot (el paquete de este mismo repositorio, síntesis local).

Escribe audio-src/lib/<nombre>.wav y audio-src/lib/manifest.json.   Uso: python tools/sonidos.py [parte/total]
"""
import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R.parent))
from earshot import api  # noqa: E402

LIB = R / "audio-src/lib"
LIB.mkdir(parents=True, exist_ok=True)
NOTAS = {"cuenco": ("note/singing_bowl", ["D3", "A3"], 8.0), "crotal": ("note/crotales", ["D6", "F6", "A6"], 3.0)}
EFECTOS = {
    "viento": ("wind/open", 14.0), "selva": ("forest/morning", 8.0), "publico": ("crowd/cheer", 7.0), "aire_suave": ("whoosh/soft", None), "aire_grave": ("whoosh/deep", None), "aire_largo": ("whoosh/long", None),
    "corte": ("whoosh_fast/tight", None), "corte_grave": ("whoosh_big/thump_airy", None), "barrido": ("swoosh/in", None), "aliento": ("rise/breath", None), "sube": ("riser/swell", None), "bombo": ("boom/deep", None), "golpe": ("impact/deep", None), "cine": ("impact/swell", None),
    "sub": ("sub_drop/long", None), "pagina": ("page/turn", None), "libro": ("book/place", None), "papel": ("paper/card", None), "tela": ("cloth/rustle", None), "vidrio": ("glass/tap", None), "luz": ("switch/industrial", None), "tecla": ("switch/small", None), "cinta": ("tape/roll", None),
    "enciende": ("power_up/synth", None), "palmada": ("clap/hands", None), "posar": ("thump/soft", None), "platillo": ("swell/cymbal", None),
}
tareas = [(f"{i}_{n.replace('#', 's')}", dict(sound=s, pitch=n, dur=d)) for i, (s, ns, d) in NOTAS.items() for n in ns] + [(k, dict(sound=s, **({"dur": d} if d else {}))) for k, (s, d) in EFECTOS.items()]
i, n = (int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/"))
man = {}
for k, kw in tareas[i::n]:
    r = api.make(None, str(LIB / f"{k}.wav"), mono=True, **kw)
    man[k] = {"diseño": r.get("sound"), **({"nota": kw["pitch"]} if "pitch" in kw else {})}
(LIB / f"manifest_{i}.json").write_text(json.dumps(man, ensure_ascii=False))
partes = sorted(LIB.glob("manifest_*.json"))
if len(partes) == n:
    (LIB / "manifest.json").write_text(json.dumps(dict(sorted({k: v for p in partes for k, v in json.loads(p.read_text()).items()}.items())), indent=1, ensure_ascii=False))
    [p.unlink() for p in partes]
print(len(man), "sonidos")
