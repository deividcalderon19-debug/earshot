"""Genera la biblioteca de sonidos de la mezcla con earshot (síntesis local, sin muestras externas).

Escribe audio-src/lib/<nombre>.wav y audio-src/lib/manifest.json (qué diseño de earshot produjo cada archivo).
Uso: python tools/sonidos.py
"""
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

LIB = pathlib.Path(__file__).resolve().parent.parent / 'audio-src' / 'lib'
sys.path.insert(0, str(LIB.parents[2]))  # earshot es el repositorio que contiene este proyecto

GAMA = ['C4', 'C#4', 'D4', 'E4', 'F4', 'F#4', 'G4', 'A4', 'Bb4', 'B4', 'C5', 'C#5', 'D5', 'E5', 'F5', 'G5', 'A5']
NOTAS = {
    'piano': ('note/felt_piano', ['D3', 'F3', 'G3', 'A3', 'Bb3', 'C4'] + GAMA[1:], 4.0),
    'guitarra': ('note/nylon_guitar', GAMA[:15], 3.0),
    'pizz': ('note/pizzicato', GAMA[:15], None),
    'marimba': ('note/marimba', GAMA[:15], 2.0),
    'arpa': ('note/harp', ['D3', 'A3', 'D4', 'F4', 'F#4', 'A4', 'C5', 'D5', 'E5', 'F5', 'F#5', 'A5', 'D6'], 4.0),
    'vibra': ('note/vibraphone', ['D4', 'F4', 'A4', 'C5', 'D5', 'E5', 'F5'], 4.0),
    'bajo': ('note/upright_bass', ['G1', 'A1', 'Bb1', 'C2', 'D2', 'E2', 'F2'], 2.2),
    'cuenco': ('note/singing_bowl', ['D3', 'A3'], 7.0),
    'campana': ('note/church_bell', ['D3', 'G3'], 6.0),
}
EFECTOS = {
    'sala': ('room_tone/quiet', 14.0),
    'reloj': ('clock/ticktock', None),
    'tecla': ('typewriter/key', None),
    'pagina': ('page/turn', None),
    'hoja': ('paper/page', None),
    'pagina_corta': ('next/page', None),
    'carton': ('paper/card', None),
    'papel': ('slide/paper', None),
    'libro_abre': ('book/open', None),
    'libro_pone': ('book/place', None),
    'libro_cierra': ('book/close', None),
    'lapiz': ('pencil/write', None),
    'sello': ('stamp/press', None),
    'cajon': ('drawer/slide', None),
    'obturador': ('camera/shutter', None),
    'trote': ('horse/trot', None),
    'relincho': ('horse/neigh', None),
    'voces': ('cafe/busy', 14.0),
    'multitud': ('crowd/cheer', None),
    'vapor': ('steam_engine/chuff', None),
    'tren': ('train/pass', None),
    'timbre': ('bicycle_bell/ring', None),
    'taller': ('factory/workshop', 12.0),
    'ciudad': ('city/street', 12.0),
    'olas': ('waves/rocks', 14.0),
    'sirena': ('ship_horn/blast', None),
    'viento': ('wind/open', 12.0),
    'fuego': ('fire/large', 8.0),
    'llamarada': ('fire/whoosh', None),
    'disparo': ('gunshot/rifle', None),
    'bombo': ('bass_drum/orchestral', None),
    'timbal': ('timpani/hit', None),
    'tambor': ('frame_drum/deep', None),
    'tom': ('tom/floor', None),
    'bombo_suave': ('kick/soft', None),
    'escobilla': ('snare/brush', None),
    'redoble': ('roll/drum', None),
    'bronce': ('brass/low', None),
    'golpe_ancho': ('boom/wide', None),
    'whoosh_suave': ('whoosh/soft', None),
    'whoosh_grave': ('whoosh/deep', None),
    'whoosh_largo': ('whoosh/long', None),
    'aliento': ('rise/breath', None),
    'tic': ('tick/wood', None),
    'destellos': ('sparkle/magic', 6.0),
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
    with ProcessPoolExecutor(2) as ex:
        for nombre, m in ex.map(hace, faltan):
            man[nombre] = m
    ruta.write_text(json.dumps(man, indent=1, ensure_ascii=False, sort_keys=True))
    print(f'{len(faltan)} sonidos nuevos, {len(trabajos)} en total')


if __name__ == '__main__':
    main()
