"""Genera la biblioteca de sonidos de la mezcla con earshot (síntesis local, sin muestras externas).

Escribe audio-src/lib/<nombre>.wav y audio-src/lib/manifest.json (qué diseño de earshot produjo cada archivo).
Uso: python tools/sonidos.py
"""
import json
import pathlib
import sys

from earshot import api

LIB = pathlib.Path(__file__).resolve().parent.parent / 'audio-src' / 'lib'
LIB.mkdir(parents=True, exist_ok=True)

NOTAS = {
    'marimba': ('note/marimba', ['D4', 'E4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'E5', 'F5', 'A5'], 2.5),
    'harp': ('note/harp', ['D4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'E5', 'F5', 'F#5', 'G5', 'A5'], 4.0),
    'piano': ('note/felt_piano', ['D4', 'E4', 'F4', 'F#4', 'G4', 'A4', 'Bb4', 'C5', 'D5'], 4.0),
    'bass': ('note/upright_bass', ['Bb1', 'C2', 'D2', 'F2', 'G2', 'A2'], 3.0),
    'bowl': ('note/singing_bowl', ['D4', 'A3'], 9.0),
}
EFECTOS = {
    # nombre: (diseño o None, petición en palabras, duración)
    'viento': ('wind/open', None, 14.0),
    'viento_hojas': ('wind/trees', None, 14.0),
    'grillos': ('night/crickets', None, 14.0),
    'campo': ('forest/morning', None, 14.0),
    'tom': ('tom/floor', None, None),
    'bombo': ('kick/deep', None, None),
    'shaker': ('shaker/tick', None, None),
    'shaker_roll': ('shaker/roll', None, None),
    'bloque': ('note/wood_block', None, None),
    'golpe_suave': ('thump/soft', None, None),
    'grava': ('step/gravel', None, None),
    'hervor': ('pot/boil', None, 8.0),
    'fuego': ('fire/small', None, 8.0),
    'whoosh_suave': ('whoosh/soft', None, None),
    'whoosh_grave': ('whoosh/deep', None, None),
    'whoosh_largo': ('whoosh/long', None, None),
    'swoosh': ('swoosh/in', None, None),
    'aliento': ('rise/breath', None, None),
    'caida_aire': ('fall/air', None, None),
    'papel': ('slide/paper', None, None),
    'papel_rasgado': ('paper/tear', None, None),
    # la caída de granos se sintetiza en tools/mezcla.py (ráfagas de clics); la molienda combina estas dos texturas
    'frotar': ('hands/rub', None, 4.0),
    'manzana_cae': ('apple/drop', None, None),
    'gota': ('water/drop', None, None),
}


def main():
    man = {}
    for inst, (sound, notes, dur) in NOTAS.items():
        for n in notes:
            name = f'{inst}_{n.replace("#", "s")}'
            r = api.make(None, str(LIB / f'{name}.wav'), sound=sound, pitch=n, dur=dur, mono=True)
            man[name] = {'design': r.get('sound'), 'pitch': n}
            print(name, r.get('sound'), file=sys.stderr)
    for name, (sound, want, dur) in EFECTOS.items():
        kw = {'mono': True}
        if dur:
            kw['dur'] = dur
        r = api.make(want, str(LIB / f'{name}.wav'), sound=sound, **kw)
        man[name] = {'design': r.get('sound'), 'request': want}
        print(name, r.get('sound'), r.get('summary', '')[:80], file=sys.stderr)
    (LIB / 'manifest.json').write_text(json.dumps(man, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
