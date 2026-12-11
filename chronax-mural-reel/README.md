# Chronax · La pintura mural en Mesoamérica: un mundo de color

Reel vertical (1080 × 1920, 30 fps, unos 105 s) hecho con Remotion, React y TypeScript. La narración, los subtítulos,
la música y la mezcla se generan con los scripts de `tools/`; el montaje se ajusta a la duración real de la voz.

## Requisitos

- Node 18 o posterior y npm.
- Python 3.11 o posterior con `edge-tts`, `numpy`, `scipy`, `soundfile`, `Pillow` y `shapely`.
- FFmpeg (lo usan `tools/build_timeline.py` y `tools/mix_audio.py`).

```bash
npm install
```

## Flujo

La mezcla final (`public/audio/mezcla.wav`) está en el repositorio, así que `npm run render` funciona sin regenerar el audio. Estos pasos rehacen todo desde cero:

```bash
python3 tools/tts.py                 # narración por escena (Edge TTS, es-MX-DaliaNeural) → build/tts/ (incluida en el repositorio)
python3 tools/build_timeline.py      # tiempos de escena y subtítulos → src/data/timeline.json, out/*.srt, out/narracion.mp3
python3 tools/make_textures.py       # estuco, piedra, grano y mapas de crecimiento del pigmento → public/tex/
python3 tools/make_map.py            # mapa de Natural Earth → src/data/map.json
python3 tools/make_music.py          # música original → build/music.wav
./tools/make_sfx.sh                  # efectos y ambientes con earshot → public/audio/sfx/
python3 tools/mix_audio.py           # voz + música + efectos, −14 LUFS → public/audio/mezcla.wav
python3 -I tools/fetch_images.py . <carpeta-temporal>   # miniaturas estándar de Wikimedia Commons (thumb.wikimedia.org)
python3 tools/build_registry.py      # registro de imágenes → src/data/images.json
python3 tools/build_credits.py       # out/creditos.md y out/creditos.csv

npm run render                       # out/chronax-pintura-mural.mp4
npm run cover                        # out/portada.png
npm run studio                       # vista previa interactiva
```

Para revisar fotogramas sueltos: `node tools/stills.mjs <carpeta> 45 660 1350`.

El MP4 de Remotion sale a 17 Mbps en rango completo (yuvj420p). Para subirlo a Instagram o TikTok conviene una copia más ligera en rango de video y BT.709:

```bash
ffmpeg -i out/chronax-pintura-mural.mp4 \
  -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -crf 19 -maxrate 12M -bufsize 24M -profile:v high -level 4.1 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a copy -movflags +faststart out/chronax-pintura-mural-redes.mp4
```

## Estructura

```
src/
  theme.ts            paleta, tipografías, zonas seguras, curvas
  timing.ts           línea de tiempo medida sobre la voz; wordAt() sincroniza con palabras
  fonts.ts            Cormorant Garamond e Inter (OFL), servidas desde public/fonts
  Reel.tsx            escenas encadenadas, subtítulos, grano, audio
  Cover.tsx           portada
  components/         revelado por pigmento, fotografía con cámara, láminas, mapa, rótulos,
                      etiqueta de procedencia, montaje sincronizado, entrada a tumba, greca, planta de Bonampak
  scenes/             S01Color … S10Cierre, Outro
  data/               timeline.json, map.json, images.json (generados) y details.ts (detalles y encuadres)
data/                 guion, notas de imágenes, metadatos de Commons
tools/                scripts de voz, tiempos, texturas, mapa, música, mezcla, imágenes y créditos
public/               audio, imágenes, texturas y fuentes
```

Las escenas piden imágenes por orden de preferencia. Si ninguna está disponible, el plano anterior se prolonga o la
escena usa el mapa del sitio con fichas de datos; no se rellena con material de otro sitio ni con reconstrucciones
inventadas. Cada imagen lleva en pantalla una etiqueta de procedencia (pintura original, fotografía del sitio,
fragmento de museo, réplica, reconstrucción o esquema).

Fuente: Arqueología Mexicana. 1995. Pintura mural. Vol. III, núm. 16, noviembre-diciembre. Editorial Raíces e
Instituto Nacional de Antropología e Historia. Créditos completos en `out/creditos.md`.
