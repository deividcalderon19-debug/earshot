"""Biblioteca de sonidos del documental, generada con earshot (el paquete de este mismo repositorio, síntesis local).

Escribe audio-src/lib/<nombre>.wav y audio-src/lib/manifest.json.   Uso: python tools/sonidos.py [parte/total]
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R.parent))
from earshot import api  # noqa: E402
LIB = R / "audio-src/lib"; LIB.mkdir(parents=True, exist_ok=True)
NOTAS = {"cuenco": ("note/singing_bowl", ["D3", "A3"], 7.0), "crotal": ("note/crotales", ["D6", "A6"], 3.0)}
EFECTOS = {
    "selva": ("jungle/night", 14.0), "bosque": ("forest/morning", 14.0), "grillos": ("night/crickets", 10.0), "viento": ("wind/open", 14.0), "ramas": ("wind/trees", 10.0), "ciudad": ("city/distant", 12.0), "gente": ("cafe/busy", 12.0), "zumbido": ("fridge/hum", 8.0), "avion": ("pass/jet", None),
    "obturador": ("camera/shutter", None), "obturador2": ("complete/shutter", None), "tic": ("tick/wood", None), "tac": ("clock/mechanical", None), "brocha": ("broom/sweep", None), "brocha2": ("delete/sweep", None), "piedra": ("break/rock", None), "tierra": ("land/dirt", None), "grava": ("step/pebbles", None), "vidrio": ("glass/tap", None), "vidrio2": ("glass/set", None), "ceramica": ("plate/ceramic", None), "papel": ("page/turn", None), "madera": ("knock/hollow", None), "gota": ("drip/plink", None), "caja": ("drawer/wood", None), "clic": ("click/mouse", None),
    "ui1": ("pro_hover_tick/glass", None), "ui2": ("pro_hover_tick/ping", None), "ui3": ("pro_click/tink", None), "ui4": ("pro_hover_tick/soft", None), "dato": ("glitch/data", None), "dato2": ("pro_glitch/sparse", None), "enciende": ("power_up/rise", None), "brillo": ("heal/glow", None), "juego": ("power_up/chip", None),
    "aire_suave": ("whoosh/soft", None), "aire_grave": ("whoosh/deep", None), "aire_largo": ("whoosh/long", None), "aire_pesado": ("whoosh/heavy", None), "sube": ("riser/swell", None), "aliento": ("rise/breath", None), "platillo": ("cymbal/reverse", None), "golpe": ("impact/deep", None), "golpe2": ("impact/swell", None), "ancho": ("boom/wide", None), "baja": ("fall/sub", None), "gong": ("gong/hit", None),
}
tareas = [(f"{i}_{n}", dict(sound=s, pitch=n, dur=d)) for i, (s, ns, d) in NOTAS.items() for n in ns] + [(k, dict(sound=s, **({"dur": d} if d else {}))) for k, (s, d) in EFECTOS.items()]
i, n = (int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/")); man = {}
for k, kw in tareas[i::n]:
    try: r = api.make(None, str(LIB / f"{k}.wav"), mono=True, **kw); man[k] = {"diseño": r.get("sound"), **({"nota": kw["pitch"]} if "pitch" in kw else {})}
    except Exception as e: print("FALTA", k, kw["sound"], str(e)[:160])
(LIB / f"manifest_{i}.json").write_text(json.dumps(man, ensure_ascii=False)); partes = sorted(LIB.glob("manifest_*.json"))
if len(partes) == n: (LIB / "manifest.json").write_text(json.dumps(dict(sorted({k: v for p in partes for k, v in json.loads(p.read_text()).items()}.items())), indent=1, ensure_ascii=False)); [p.unlink() for p in partes]
print(len(man), "sonidos")
