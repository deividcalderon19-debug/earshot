"""Genera la biblioteca de ambientes y efectos con earshot (síntesis local, sin muestras de terceros) → audio-src/lib/*.wav"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
LIB = Path(__file__).resolve().parent.parent / "audio-src/lib"; sys.path.insert(0, str(LIB.parents[2]))
EF = {"viento": ("wind/open", 14), "sierra": ("wind/mountain", 14), "arboles": ("wind/trees", 14), "bosque": ("forest/morning", 14), "selva": ("jungle/night", 14), "grillos": ("night/crickets", 14), "olas": ("waves/rocks", 14), "orilla": ("waves/pebbles", 14), "fogata": ("fire/camp", 12), "fuego": ("fire/large", 10),
      "voces": ("cafe/busy", 14), "ciudad": ("city/street", 14), "ciudad_lejos": ("city/distant", 14), "taller": ("factory/workshop", 14), "sala": ("room_tone/quiet", 14), "abismo": ("drone/dark", 14), "multitud": ("crowd/cheer", None), "campana": ("note/church_bell", 6), "mallete": ("gavel/strike", None), "caballo": ("horse/trot", None), "relincho": ("horse/neigh", None), "gallo": ("rooster/crow", None), "perro": ("dog/bark", None), "gallina": ("chicken/cluck", None), "rana": ("frog/croak", None),
      "yunque": ("anvil/strike", None), "martillo": ("hammer/nail", None), "mazo": ("hammer/drop", None), "cadena": ("chain/rattle", None), "crujido": ("door/creak", None), "gota": ("water/drop", None), "monedas": ("coins/handful", None), "moneda": ("coin/drop", None), "vapor": ("steam_engine/chuff", None), "silbato": ("train/horn", None), "tren": ("train/pass", None), "sirena": ("ship_horn/blast", None), "trueno": ("thunder/distant", None),
      "pagina": ("page/turn", None), "papel": ("paper/page", None), "carton": ("paper/card", None), "desliza": ("slide/paper", None), "lapiz": ("pencil/write", None), "sello": ("stamp/press", None), "libro": ("book/open", None), "tecla": ("typewriter/key", None), "obturador": ("camera/shutter", None), "tic": ("clock/tick", None), "reloj": ("clock/mechanical", 10), "destello": ("sparkle/magic", 5), "espada": ("sword/draw", None), "piedra": ("hit/wood", None),
      "soplo": ("whoosh/soft", None), "aire": ("whoosh/airy", None), "grave": ("whoosh/deep", None), "largo": ("whoosh/long", None), "tela": ("whoosh/cloth", None), "gran": ("whoosh_big/deep", None), "subida": ("riser/swell", None), "golpe": ("boom/deep", None), "golpe2": ("boom/wide", None), "sub": ("sub_drop/long", None), "platillo": ("swell/cymbal", None), "gong": ("swell/gong", None)}
def hace(q):
    from earshot import api
    n, (s, d) = q
    try: r = api.make(None, str(LIB / f"{n}.wav"), sound=s, mono=True, **({"dur": d} if d else {})); return n, r.get("sound", s)
    except Exception as e: return n, f"ERROR {type(e).__name__}: {str(e)[:120]}"
if __name__ == "__main__":
    LIB.mkdir(parents=True, exist_ok=True)
    F = LIB / "origen.json"; M = {k: v for k, v in (json.load(open(F)) if F.exists() else {}).items() if (LIB / f"{k}.wav").exists()}
    with ProcessPoolExecutor(3) as ex: M |= dict(ex.map(hace, [q for q in EF.items() if q[0] not in M]))
    json.dump(M, open(LIB / "origen.json", "w"), ensure_ascii=False, indent=1); print(len(M), "sonidos", {k: v for k, v in M.items() if v.startswith("ERROR")})
