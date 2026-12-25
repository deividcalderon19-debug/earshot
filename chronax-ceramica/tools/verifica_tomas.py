"""Comprueba que cada plano con toma 3D tenga en public/cache3d todos los cuadros que va a pedir.

Lee las ventanas <Plano de a> directamente de src/scenes. Uso: python tools/verifica_tomas.py
"""
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
FPS = 30
TL = json.loads((R / 'src/data/timeline.json').read_text())
CUES = json.loads((R / 'src/data/cues.json').read_text())
fallos = total = 0
for esc in TL['scenes']:
    sid, n0 = esc['id'], round(esc['from'] * FPS)
    src = (R / f'src/scenes/{sid.upper()}.tsx').read_text()
    vals = {}

    def num(e):
        e = re.sub(r"cue\('(\w+)', '(\w+)'\)", lambda m: str(CUES[m[1]][m[2]]), e)
        e = re.sub(r'\(i < 3 \? 0\.02 : 0\)', '(0.02 if i < 3 else 0)', e)
        return eval(e, {'__builtins__': {}}, vals)

    for nombre, expr in re.findall(r'const (\w+) = (\[?[^;{}]*?\]?);', src):
        try:
            vals[nombre] = num(expr)
        except Exception:
            pass
    planos = re.findall(r'<Plano [^>]*?de=\{([^}]*)\} a=\{([^}]*)\}[^>]*>\s*<Capa3D id=(?:"(\w+)"|\{x\.id\})', src)
    ventanas = []
    for de, a, tid in planos:
        if tid:
            ventanas.append((tid, num(de), num(a)))
        else:
            for i, t in enumerate(('e6a', 'e6b', 'e6c', 'e6d')):
                vals['i'] = i
                ventanas.append((t, num(de), num(a)))
    for tid, de, a in ventanas:
        pide = [f for f in range(TL['durationInFrames'] if 'durationInFrames' in TL else round(TL['totalSeconds'] * FPS))
                if de - 1e-4 <= (f - n0) / FPS < a and esc['from'] - 0.4 <= f / FPS < esc['to'] + 0.45]
        faltan = [f for f in pide if not (R / f'public/cache3d/{tid}/{f:05d}.jpg').exists()]
        total += len(pide)
        fallos += len(faltan)
        print(f'{tid}: {len(pide)} cuadros' + (f', FALTAN {faltan}' if faltan else ''))
print(f'{total} cuadros pedidos, {fallos} faltantes')
raise SystemExit(1 if fallos else 0)
