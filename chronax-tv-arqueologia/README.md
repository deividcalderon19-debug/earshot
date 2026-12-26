# Cuando la arqueología llegó a la televisión mexicana

Reel documental vertical para Chronax (1080 × 1920, 30 fps, 2 min 33 s), hecho con Remotion, React y Three.js.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/chronax-tv-arqueologia.mp4` | Video final: H.264, AAC, −14 LUFS |
| `entregables/portada.png` | Portada vertical |
| `entregables/subtitulos/chronax-tv-arqueologia.srt` | Subtítulos por separado (ya van incrustados en el video) |
| `entregables/narracion/` | Narración completa, alineada con el video, y las nueve locuciones sueltas |
| `entregables/modelos/` | 16 escenas 3D en GLB, con cámara y animación |
| `entregables/descripcion.txt` | Texto para la publicación, con créditos |
| `CREDITOS.md` | Autoría, licencias y procedencia de imágenes, modelos y sonido |
| `docs/registro.csv` | Registro de fotografías, mapas y modelos en una sola tabla |
| `docs/fuentes.md` | Bibliografía, datos con reservas y decisiones de contenido |

El resto de la carpeta es el proyecto editable.

## Cómo se arma

La duración de las escenas sale de la narración. `tools/linea_tiempo.py` lee los tiempos de cada palabra y escribe `src/data/timeline.json`; cortes, rótulos, música y efectos se anclan a palabras concretas con `dice(escena, palabra)`. Si cambia la voz, todo se vuelve a ajustar.

```
data/                  guion y cortes de los subtítulos
public/                fotografías, modelos, texturas de los mapas, tipografías y mezcla de audio
src/mundo/             motor 3D, televisores, cámaras, ciudad, mapas y personajes
src/mundo/vistas/      los 41 planos, agrupados por escena
src/mundo/planos.ts    orden de los planos y sus fundidos
src/data/etiquetas.ts  identificación y crédito de cada imagen en pantalla
src/ui/                título, rótulos, subtítulos y cierre
tools/                 voz, tiempos, imágenes, música, efectos, mezcla, render y exportación
```

## Uso

```bash
npm install
npm run studio        # vista previa
npm run borrador      # video completo a media resolución
npm run render        # render final por tramos; si se interrumpe, continúa donde se quedó
npm run portada
npm run modelos       # vuelve a exportar los GLB
npm run registro      # vuelve a escribir CREDITOS.md y docs/registro.csv
```

Sin tarjeta gráfica, el render final tarda más de una hora. Con GPU, `GL=angle npm run render`.

Para rehacer el sonido hacen falta Python 3 con NumPy, SciPy, soundfile, mido y pyloudnorm, FluidSynth con el banco MuseScore General y el paquete earshot de este repositorio:

```bash
python3 tools/sonidos.py && python3 tools/musica.py && npm run audio
```

La voz se regenera con `python3 tools/tts.py` seguido de `python3 tools/linea_tiempo.py`.

## Sobre los modelos GLB

Cada archivo contiene la escena de un plano con su cámara y los movimientos muestreados a 12 cuadros por segundo. Se abren en Blender, en el visor 3D de Windows o en cualquier editor compatible con glTF. Las pantallas muestran una imagen fija, porque el efecto de cinescopio, el polvo y los resplandores son sombreadores propios que el formato no admite. Los escaneos de terceros conservan la licencia de su autor, indicada en `CREDITOS.md`.

Las fotografías originales y los escaneos sin simplificar no se incluyen por su peso; los enlaces están en `CREDITOS.md`.
