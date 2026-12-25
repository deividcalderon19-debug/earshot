# CHRONAX · ¿Cómo ha cambiado la forma de escribir la historia de México?

Reel vertical de 91 segundos (1080 × 1920, 30 fps) basado en Hira de Gortari Rabiela, «La historiografía mexicana y lo contemporáneo», *Historias*, núm. 24, INAH, 1990, pp. 45-53.

## Archivos para publicar

| Archivo | Contenido |
|---|---|
| `entregables/chronax-historiografia.mp4` | Video final para TikTok, Reels y Shorts |
| `entregables/portada.png` | Portada, legible también en el recorte 3:4 del perfil |
| `entregables/chronax-historiografia.srt` | Subtítulos (el video ya los lleva incrustados) |
| `entregables/descripcion.txt` | Texto para la publicación, con créditos |

Antes de publicar conviene leer `CREDITOS.md`: cuatro imágenes del INAH no admiten uso comercial.

## Escenas

| Escena | Tiempo | Archivo | Tomas 3D |
|---|---|---|---|
| 1. ¿Quién escribe la historia? | 0:00-0:10.6 | `src/scenes/S1.tsx` | `blender/e1_biblioteca.py` (biblioteca, máquina de escribir, libro y línea del tiempo) |
| 2. Historiografía del siglo XIX | 0:10.6-0:22.6 | `src/scenes/S2.tsx` | `src/three/tomas/mapa.ts` (mapa de 1847 con relieve) |
| 3. Porfiriato y Revolución | 0:22.6-0:36.6 | `src/scenes/S3.tsx` | `blender/e3_calle.py`, `src/three/tomas/hojas.ts` |
| 4. Profesionalización | 0:36.6-0:47.9 | `src/scenes/S4.tsx` | `blender/e4_escritorio.py`, `src/three/tomas/exilio.ts` |
| 5. 1968 | 0:47.9-1:02.0 | `src/scenes/S5.tsx` | `src/three/tomas/campus.ts` |
| 6. Ciencias sociales | 1:02.0-1:13.4 | `src/scenes/S6.tsx` | `src/three/tomas/red.ts` |
| 7. Reflexión final y créditos | 1:13.4-1:31.1 | `src/scenes/S7.tsx` | `src/three/tomas/galeria.ts` |

Los tiempos salen de la narración (`src/data/timeline.json`). La voz marca la duración de cada escena.

## Cómo está organizado

- `audio-src/narracion/`: voz por escena en MP3 y marcas de tiempo por palabra.
- `audio-src/stems/`: narración, música y efectos por separado, con la ganancia final.
- `blender/`: escenas de Cycles escritas en Python.
- `docs/fuentes.md`: qué afirma el autor, qué se verificó aparte y qué decisiones de edición se tomaron.
- `public/img/`: imágenes de archivo preparadas. `public/prof/`: mapas de profundidad para el parallax.
- `public/recreaciones/`: portada, periódicos y carteles recreados.
- `src/`: montaje en Remotion y tomas de Three.js.
- `tools/`: narración, línea de tiempo, imágenes, relieve, sonido y mezcla.

## Reproducir el video

Requiere Node 20 o posterior, FFmpeg y Python 3.11 o posterior.

```bash
npm install
npm run studio      # previsualización
npm run tomas       # prerrenderiza las tomas de Three.js en public/cache3d
npm run render      # out/imagen.mp4, por tramos y sin audio
npm run entrega     # entregables/chronax-historiografia.mp4
npm run cover       # portada
```

Los cuadros de Blender ya están en `public/blender/`. Para rehacerlos:

```bash
pip install bpy numpy pillow
cd blender
python e1_biblioteca.py a      # también b y c
python e3_calle.py
python e4_escritorio.py
```

En esta entrega se renderizó un cuadro de cada dos, tres o cuatro, según la toma, y los intermedios se interpolaron con RIFE (`tools/interpola.py`). Sin las opciones `--paso`, `--escala` y `--muestras` se renderizan todos a calidad completa.

Para cambiar la narración se edita `tools/narracion.json` y se ejecutan `tools/tts.py` (Edge TTS) o `tools/tts_azure.py` (Azure Speech), `tools/linea_tiempo.py` y `tools/mezcla.py`. Los efectos y las notas se generan con `tools/sonidos.py`, que usa el paquete earshot de este repositorio.
