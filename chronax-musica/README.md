# De los sonidos prehispánicos al rock y al metal: la arqueología en la música mexicana

Reel documental vertical para Chronax (1080 × 1920, 30 fps, 2 min 27 s), hecho con Remotion, React y Three.js.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/chronax-musica.mp4` | Video final: H.264 a 5 Mb/s, BT.709, AAC 256 kb/s, −14 LUFS |
| `entregables/chronax-musica.srt` | Subtítulos por separado (ya van incrustados en el video) |
| `entregables/portada.png` | Portada; el título queda dentro del recorte 3:4 del perfil |
| `entregables/descripcion.txt` | Texto para la publicación, con créditos |
| `CREDITOS.md` | Licencias y procedencia de imágenes, modelos y sonido |
| `docs/fuentes.md` | Fuentes, datos no confirmados y decisiones de contenido |

## Cómo se arma

La duración de las escenas sale de la narración. `tools/linea_tiempo.py` lee los tiempos de cada palabra y escribe `src/data/timeline.json`; cortes, rótulos, música y efectos se anclan a palabras concretas con `dice(escena, palabra)`. Si cambia la voz, todo se vuelve a ajustar.

```
data/                  guion y cortes de los subtítulos
src/mundo/             motor 3D, conjuntos (orquesta, escenario, plaza) y ondas sonoras
src/mundo/vistas/      los 37 planos, agrupados por escena
src/mundo/planos.ts    orden de los planos y sus fundidos
src/data/etiquetas.ts  identificación y crédito de cada imagen en pantalla
src/ui/                título, rótulos, subtítulos y cierre
tools/                 voz, tiempos, imágenes, música, efectos, mezcla y render
```

## Uso

```bash
npm install
npm run studio        # vista previa
npm run borrador      # video completo a media resolución
npm run render        # render final por tramos; si se interrumpe, continúa donde se quedó
npm run portada
```

Sin tarjeta gráfica, el render final puede tardar más de una hora. Con GPU, `GL=angle npm run render`.

Para rehacer el sonido hacen falta Python 3 con NumPy, SciPy, soundfile, mido y pyloudnorm, FluidSynth con el banco MuseScore General y el paquete earshot de este repositorio:

```bash
python3 tools/sonidos.py && python3 tools/musica.py && npm run audio
```

La voz se regenera con `python3 tools/tts.py` seguido de `python3 tools/linea_tiempo.py`.

Las fotografías originales y los escaneos sin simplificar no se incluyen por su peso; los enlaces están en `CREDITOS.md`.
