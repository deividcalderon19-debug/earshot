# La arqueología detrás del fútbol mexicano

Reel documental vertical para Chronax (1080 × 1920, 30 fps, 2 min 5 s), hecho con Remotion, React y Three.js.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/chronax-arqueologia-futbol.mp4` | Video final: H.264, AAC, −14 LUFS |
| `entregables/portada.png` | Portada vertical |
| `entregables/subtitulos/chronax-arqueologia-futbol.srt` | Subtítulos por separado (ya van incrustados en el video) |
| `entregables/narracion/` | Narración completa, alineada con el video |
| `entregables/descripcion.txt` | Texto para la publicación, con créditos |
| `CREDITOS.md` | Autoría, licencias y procedencia de imágenes, modelos y sonido |
| `docs/registro.csv` | Registro de fotografías, mapa y modelos en una sola tabla |
| `docs/fuentes.md` | Bibliografía, datos con reservas e imágenes que no se encontraron |

El resto de la carpeta es el proyecto editable.

## Cómo se arma

La duración de las escenas sale de la narración. `tools/linea_tiempo.py` lee los tiempos de cada palabra y escribe `src/data/timeline.json`; cortes, rótulos, música y efectos se anclan a palabras concretas con `dice(escena, palabra)`. Si cambia la voz, todo se vuelve a ajustar.

```
data/                  guion y cortes de los subtítulos
public/                fotografías, modelos, texturas, tipografías y mezcla de audio
src/mundo/             motor 3D, estadio, cancha, camisetas, balones y mapa
src/mundo/vistas/      los planos, agrupados por escena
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
npm run registro      # vuelve a escribir CREDITOS.md y docs/registro.csv
```

Para rehacer el sonido hacen falta Python 3 con NumPy, SciPy, soundfile, mido y pyloudnorm, FluidSynth con el banco MuseScore General y el paquete earshot de este repositorio:

```bash
python3 tools/sonidos.py && python3 tools/musica.py && npm run audio
```

La voz se regenera con `python3 tools/tts.py` seguido de `python3 tools/linea_tiempo.py`.

Las fotografías originales y los escaneos sin simplificar no se incluyen por su peso; los enlaces están en `CREDITOS.md`.
