"""Genera la biblioteca de sonidos de la mezcla con earshot (síntesis local, sin muestras externas).

Escribe audio-src/lib/<nombre>.wav y audio-src/lib/manifest.json (qué diseño de earshot produjo cada archivo).
Uso: python tools/sonidos.py
"""
import json
import pathlib
from concurrent.futures import ProcessPoolExecutor

LIB = pathlib.Path(__file__).resolve().parent.parent / 'audio-src' / 'lib'

NOTAS = {
    'kalimba': ('note/kalimba', ['D4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'Eb5', 'F5', 'G5'], None),
    'marimba': ('note/marimba', ['G3', 'Bb3', 'C4', 'D4', 'Eb4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5'], 2.5),
    'harp': ('note/harp', ['G3', 'D4', 'G4', 'A4', 'Bb4', 'B4', 'C5', 'D5', 'F5', 'G5', 'A5', 'B5'], 4.0),
    'piano': ('note/felt_piano', ['G3', 'Bb3', 'B3', 'C4', 'D4', 'Eb4', 'F4', 'G4', 'A4', 'Bb4', 'B4', 'C5', 'D5'], 4.0),
    'bass': ('note/upright_bass', ['Eb2', 'F2', 'G1', 'Bb1', 'C2', 'D2', 'G2'], 2.0),
    'vibes': ('note/vibraphone', ['G4', 'Bb4', 'C5', 'D5', 'F5', 'G5'], 4.0),
    'bowl': ('note/singing_bowl', ['G3', 'D4'], 8.0),
}
EFECTOS = {
    'viento': ('wind/open', 12.0),
    'grillos': ('night/crickets', 12.0),
    'campo': ('forest/morning', 12.0),
    'fuego': ('fire/camp', 10.0),
    'fuego_chico': ('fire/small', 8.0),
    'llamarada': ('fire/whoosh', None),
    'zumbido': ('fridge/hum', 12.0),
    'tambor': ('frame_drum/deep', None),
    'tom': ('tom/floor', None),
    'conga': ('conga/muted', None),
    'sonaja': ('shaker/tick', None),
    'bloque': ('note/wood_block', None),
    'golpe': ('thump/soft', None),
    'golpe_ancho': ('boom/wide', None),
    'tierra': ('land/dirt', None),
    'grava': ('step/pebbles', None),
    'brocha': ('slide/sweep', None),
    'brocha_larga': ('broom/sweep', None),
    'quiebre': ('plate/break', None),
    'loza': ('plate/ceramic', None),
    'taza': ('cup/set', None),
    'frotar': ('hands/rub', 3.0),
    'manos_barro': ('step/mud', None),
    'interruptor': ('switch/panel', None),
    'vidrio': ('tick/glass', None),
    'destellos': ('sparkle/magic', 6.0),
    'papel': ('slide/paper', None),
    'whoosh_suave': ('whoosh/soft', None),
    'whoosh_grave': ('whoosh/deep', None),
    'whoosh_largo': ('whoosh/long', None),
    'llega': ('swoosh/in', None),
    'aliento': ('rise/breath', None),
    'caida_aire': ('fall/air', None),
    'caida_grave': ('fall/sub', None),
}


def hace(trabajo):
    from earshot import api

    nombre, kw = trabajo
    r = api.make(None, str(LIB / f'{nombre}.wav'), mono=True, **kw)
    return nombre, {'design': r.get('sound'), **{k: v for k, v in kw.items() if k == 'pitch'}}


def main():
    LIB.mkdir(parents=True, exist_ok=True)
    trabajos = []
    for inst, (sonido, notas, dur) in NOTAS.items():
        for n in notas:
            trabajos.append((f'{inst}_{n}', {'sound': sonido, 'pitch': n, **({'dur': dur} if dur else {})}))
    for nombre, (sonido, dur) in EFECTOS.items():
        trabajos.append((nombre, {'sound': sonido, **({'dur': dur} if dur else {})}))
    faltan = [t for t in trabajos if not (LIB / f'{t[0]}.wav').exists()]
    ruta = LIB / 'manifest.json'
    man = json.loads(ruta.read_text()) if ruta.exists() else {}
    with ProcessPoolExecutor(3) as ex:
        for nombre, m in ex.map(hace, faltan):
            man[nombre] = m
    ruta.write_text(json.dumps(man, indent=1, ensure_ascii=False, sort_keys=True))
    print(f'{len(faltan)} sonidos nuevos, {len(trabajos)} en total')


if __name__ == '__main__':
    main()
