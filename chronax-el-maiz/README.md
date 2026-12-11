# CHRONAX · El maíz. El origen de una civilización

Reel vertical de divulgación arqueológica (1080 × 1920, 30 fps, H.264 + AAC, unos 97 s) hecho con Remotion, React y TypeScript. La narración, la música y los efectos se generan y mezclan con los scripts de `tools/`.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/chronax-el-maiz.mp4` | Video final: 1080 × 1920, 30 fps, 97,2 s, H.264 High yuv420p BT.709 (unos 5,2 Mbps), AAC 256 kbps 48 kHz, -14 LUFS |
| `entregables/chronax-el-maiz.srt` | Subtítulos independientes (32 bloques, máximo dos líneas) |
| `entregables/portada.png` | Portada vertical para Instagram y TikTok |
| `CREDITOS.md` | Procedencia y licencia de cada imagen, sonido, tipografía y voz |

## Estructura

```
src/
  ElMaiz.tsx            composición principal: escenas, transiciones, subtítulos, grano y audio
  Portada.tsx           portada (composición de un fotograma)
  scenes/S1…S8          una escena por archivo
  components/           mapa SVG, ilustraciones botánicas, mazorcas, fichas, títulos, transiciones, subtítulos
  data/timeline.json    tiempos reales de la narración (escenas, palabras, subtítulos); lo genera tools/linea_tiempo.py
  data/cues.json        momentos clave de cada escena, compartidos por las animaciones y la mezcla de audio
  data/mapa.json        México proyectado (Natural Earth); lo genera tools/mapa.py
public/
  img/                  recortes y fotografías tratadas, nombradas por escena y procedencia
  tex/                  texturas de papel, tierra y grano
  fonts/                tipografías OFL
  audio/mezcla.flac     mezcla final que usa el video
audio-src/
  narracion/            narración por escena (mp3) y tiempos de cada palabra
  stems/                narración, música y efectos por separado (FLAC)
tools/                  scripts de preparación: voz, línea de tiempo, mapa, texturas, imágenes, sonidos y mezcla
```

Las duraciones de las escenas salen de la pista de narración: `tools/linea_tiempo.py` lee los tiempos de cada palabra, reparte pausas entre escenas y escribe `timeline.json` y el SRT. Si se cambia la voz, todo lo demás se ajusta al volver a ejecutar la cadena.

## Cómo regenerar

Requisitos: Node 18 o posterior, FFmpeg y Python 3.11 o posterior con `edge-tts`, `numpy`, `scipy`, `soundfile`, `pillow`, `rembg[cpu]` y `earshot`.

```bash
npm install

# 1. voz y tiempos (solo si cambia el guion o la voz)
python tools/tts.py                 # audio-src/narracion/*.mp3 y *.words.json
python tools/linea_tiempo.py        # src/data/timeline.json y entregables/chronax-el-maiz.srt

# 2. recursos visuales (ya incluidos en public/)
python tools/texturas.py
python tools/mapa.py                # necesita los geojson de Natural Earth
python tools/preparar_imagenes.py   # necesita assets-src/ (descargas de The Met, LoC y Commons)

# 3. audio
python tools/sonidos.py             # biblioteca de sonidos en audio-src/lib
python tools/mezcla.py              # public/audio/mezcla.flac y audio-src/stems/

# 4. video
npm run studio                      # vista previa interactiva
npm run render                      # out/chronax-el-maiz.mp4 (JPEG de Chrome: rango completo BT.601)
npm run entrega                     # entregables/chronax-el-maiz.mp4 (yuv420p BT.709, rango limitado, faststart)
npm run cover                       # entregables/portada.png
```

Para usar una narración grabada: guardar un archivo por escena en `audio-src/narracion/s1.mp3` … `s8.mp3`, generar los tiempos de palabra (por ejemplo con Whisper) en el mismo formato que `*.words.json` (`[{"t": inicio, "d": duración, "w": "palabra"}]`) y repetir los pasos 1 (solo `linea_tiempo.py`), 3 y 4.

`remotion.config.ts` usa la variable `REMOTION_CHROME` o, si existe, el Chrome headless de `/opt/pw-browsers`; sin ninguno de los dos, Remotion descarga su propio navegador.

## Comprobaciones realizadas

- `npx tsc --noEmit` sin errores.
- Revisión de fotogramas de cada escena: textos dentro de los márgenes seguros, sin cortes ni imágenes deformadas.
- Transcripción de la narración con faster-whisper para verificar la pronunciación de los términos nahuas y mayas.
- Transcripción de la mezcla final: la música no enmascara la voz (el texto reconocido coincide con el de la narración sola).
- Archivo final: 2 917 fotogramas, 97,24 s, audio y video de la misma duración.
- Sonoridad de la mezcla: -14 LUFS integrados, pico real por debajo de -1 dBTP (FFmpeg `ebur128`).
- Subtítulos: máximo dos líneas y 36 caracteres por línea, sincronizados palabra por palabra con la narración.
