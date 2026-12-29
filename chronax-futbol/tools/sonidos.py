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
    "grada": ("crowd/cheer", 7.0), "aplauso": ("applause/audience", 5.0), "silbato": ("whistle/referee", None), "patada": ("ball/kick", None), "bote": ("ball/bounce", None), "bandera": ("cloth/flag", None), "tela": ("cloth/rustle", None), "pasto": ("step/lawn", None),
    "calle": ("city/street", 8.0), "selva": ("jungle/night", 8.0), "viento": ("wind/open", 8.0), "grillos": ("night/crickets", 6.0),
    "martillo": ("hammer/nail", None), "yunque": ("anvil/strike", None), "taladro": ("jackhammer/burst", 3.0), "metal": ("metal/drop", None), "grava": ("step/gravel", None),
    "piedra": ("break/rock", None), "tierra": ("drop/sack", None), "obturador": ("camera/shutter", None), "caja": ("cash_register/open", None), "monedas": ("coins/handful", None), "pagina": ("page/turn", None), "destello": ("shine/sweep", None), "chispa": ("gem/sparkle", None),
    "desliza": ("swipe/glide", None), "aparece": ("thump/appear", None), "aire_suave": ("whoosh/soft", None), "aire_grave": ("whoosh/deep", None), "aire_largo": ("whoosh/long", None), "corte": ("whoosh_fast/tight", None), "pasa": ("pass/air", None),
    "aliento": ("rise/breath", None), "sube": ("riser/swell", None), "tension": ("rise/tension", None), "bombo": ("boom/deep", None), "golpe": ("impact/deep", None), "amplio": ("boom/wide", None), "metalazo": ("braam/brass", None), "sub": ("sub_drop/long", None), "platillo": ("swell/cymbal", None), "gong": ("gong/hit", None),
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
