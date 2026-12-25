# Chronax · Cerámica prehispánica: las historias que guarda el barro

Reel vertical de divulgación arqueológica (1080 × 1920, 30 fps, 94 s) hecho con Remotion, React, TypeScript y Three.js. La narración, los modelos, la música y los efectos se generan con los scripts de `tools/`.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/chronax-ceramica.mp4` | Video final: 2 819 cuadros, H.264 High, yuv420p BT.709, unos 5,9 Mbps; AAC a 256 kbps y 48 kHz, −14 LUFS |
| `entregables/chronax-ceramica.srt` | Subtítulos independientes, 35 bloques de dos líneas como máximo |
| `entregables/portada.png` | Portada vertical |
| `CREDITOS.md` | Procedencia y licencia de cada recurso |
| `docs/fuentes.md` | Página del libro que respalda cada dato y cada modelo |

## Estructura

```
src/
  CeramicaPrehispanica.tsx   composición principal: escenas, grano, subtítulos y audio
  Portada.tsx                portada
  scenes/S1…S8               capa 2D de cada escena: fotografías, rótulos, línea del tiempo, guías
  three/motor.ts             render por acumulación: varias muestras por cuadro, con profundidad de campo
  three/tomas/e1…e8          las 18 tomas tridimensionales
  components/                etiquetas, fichas, línea del tiempo, fotografía, subtítulos, marca
  lib/                       reloj por escena, transiciones, curvas de animación
  data/timeline.json         tiempos reales de la narración (tools/linea_tiempo.py)
  data/cues.json             instantes clave que comparten las animaciones y la mezcla de audio
  data/plan.json             ventana de cada toma 3D
public/
  img/  modelos/  tex/  fonts/  audio/
audio-src/
  narracion/                 voz por escena y tiempos de cada palabra
  stems/                     narración, música y efectos por separado (FLAC)
tools/                       voz, línea de tiempo, modelos, texturas, relieve, sonidos, mezcla y render
```

## Cómo regenerar

Requisitos: Node 18 o posterior, FFmpeg y Python 3.11 o posterior.

```bash
npm install
npm run studio       # vista previa; el 3D se calcula en vivo

npm run tomas        # calcula las tomas 3D en public/cache3d (reanudable; cerca de 2 h con 4 núcleos y sin GPU)
python tools/verifica_tomas.py   # confirma que no falte ningún cuadro
npm run render       # out/chronax-ceramica.mp4, con las tomas ya calculadas
npm run entrega      # entregables/chronax-ceramica.mp4, en BT.709 y rango limitado
npm run cover        # entregables/portada.png
```

`npm run tomas` necesita Playwright instalado y visible para Node (`NODE_PATH` si es global). Si cambia una toma, hay que borrar su carpeta en `public/cache3d/` y volver a ejecutarlo. Para revisar rápido, `REMOTION_CALIDAD3D=1,0.3 npm run fotogramas -- out/rev 0.33 s3:5.5 s7:2.6` saca cuadros sueltos por escena y segundo con el 3D en baja calidad.

Los recursos de `public/` ya vienen generados. Para rehacerlos:

```bash
pip install edge-tts numpy scipy soundfile pillow scikit-image trimesh shapely networkx "rembg[cpu]"
pip install -e ..                    # earshot, en la raíz del repositorio

python tools/tts.py                  # voz; con una clave de Azure Speech, tools/tts_azure.py
python tools/linea_tiempo.py         # src/data/timeline.json y el SRT
python tools/vasijas.py              # vasijas, fragmentos y texturas
python tools/figurilla.py
python tools/manos.py DIR            # DIR con la malla base de MakeHuman
python tools/relieve.py              # necesita assets-src/dem y assets-src/ne
python tools/recortar.py             # necesita assets-src/fotos
python tools/sonidos.py              # biblioteca de sonidos en audio-src/lib
python tools/mezcla.py               # public/audio/mezcla.flac y stems
```

Las escenas duran lo que dura la voz. `tools/linea_tiempo.py` lee los tiempos de cada palabra y escribe la línea de tiempo; si se cambia la narración, hay que revisar `src/data/cues.json` y `src/data/plan.json`, que guardan instantes relativos al inicio de cada escena, y volver a calcular las tomas.

## Comprobaciones realizadas

- `npm run typecheck` sin errores y las 18 tomas completas según `tools/verifica_tomas.py`.
- Revisión de cuadros de cada escena y de las siete uniones, con textos dentro de las zonas seguras.
- Archivo final: 2 819 cuadros, 93,97 s; audio y video terminan a la vez. El único negro intermedio es el corte entre la frase final y la marca.
- Mezcla a −14 LUFS integrados con pico real de −1,8 dBTP (`ebur128` de FFmpeg).
- Transcripción de la mezcla final con faster-whisper: el texto coincide con el guion, salvo dos faltas de ortografía del reconocedor.
