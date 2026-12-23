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
NOTAS = {
    "marimba": ("note/marimba", ["D3", "F3", "G3", "A3", "C4", "D4", "F4", "G4", "A4", "C5", "D5"], 2.5),
    "arpa": ("note/harp", ["D4", "E4", "F4", "G4", "A4", "Bb4", "C5", "D5", "E5", "F5", "F#5", "A5"], 4.0),
    "bajo": ("note/upright_bass", ["Bb1", "C2", "D2", "F2", "G2", "A2"], 3.5),
    "cuenco": ("note/singing_bowl", ["D3", "A3", "D4"], 9.0),
    "crotal": ("note/crotales", ["D6", "F6", "A6"], 3.0),
}
EFECTOS = {
    "viento": ("wind/open", 14.0), "viento_alto": ("wind/mountain", 12.0), "tom": ("tom/floor", None), "bombo": ("boom/deep", None), "golpe_piedra": ("impact/deep", None),
    "sonaja": ("shaker/tick", None), "sonaja_larga": ("shaker/roll", None), "madera": ("note/wood_block", None), "aire_suave": ("whoosh/soft", None), "aire_grave": ("whoosh/deep", None),
    "aire_largo": ("whoosh/long", None), "barrido": ("swoosh/in", None), "aliento": ("rise/breath", None), "sub": ("sub/swell", None), "papel": ("slide/paper", None), "pagina": ("paper/page", None),
    "posar": ("thump/soft", None), "agua": ("water/pour", 6.0),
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
