# La arqueología mexicana del futuro

Documental vertical de CHRONAX (1080 × 1920, 30 fps, 4:09). Pregunta de partida: ¿cómo investigaremos el pasado en 2050?

Los archivos para publicar están en `entregables/`:

| Archivo | Contenido |
|---|---|
| `chronax-arqueologia-2050.mp4` | Video final |
| `portada.png` | Portada vertical, con el texto dentro del recorte 3:4 |
| `subtitulos/chronax-arqueologia-2050.srt` | Subtítulos |
| `narracion/` | Narración completa y por escena |
| `referencias.md` | Referencias bibliográficas |
| `descripcion.txt` | Descripción completa; hay versiones que caben en TikTok y en Instagram |

`CREDITOS.md` reúne autoría y licencia de fotografías, modelos 3D, datos y tipografías.

## Cómo se distinguen los datos de las proyecciones

Cada toma tiene un estado en `src/data/tomas.json`, y la etiqueta superior del video lo muestra:

- `doc`: fotografía, mapa publicado o dato con fuente.
- `esq`: esquema o simulación que explica un método.
- `hip`: reconstrucción hipotética.
- `pro`: proyección a 2050.

Las imágenes generadas con IA llevan además un aviso propio (`GENERADAS` en `src/data/textos.ts`).

## Estructura

- `data/`: guion, referencias, registro de fotos, imágenes generadas y piezas.
- `src/`: montaje en Remotion (rótulos, subtítulos por palabra, gráficos y portada).
- `blender/`: escenas 3D en Blender (Teotihuacan, ADN, avión, obsidiana, galería y juego).
- `tools/`: narración, tiempos, nubes de puntos LiDAR, mapas, tratamiento de fotos, música, efectos, mezcla y render.

## Volver a generar el video

Requiere Node 22, Python 3.13, FFmpeg y FluidSynth con el banco `MuseScore_General_Full.sf3`.

```bash
npm install
pip install -r requirements.txt
python tools/tts.py && python tools/linea_tiempo.py && python tools/plan.py   # voz y tiempos
python tools/musica.py && python tools/sonidos.py && python tools/mezcla.py    # sonido
python tools/profundidad.py fotos-src/* public/img/gen/*                       # relieve de fotos e imágenes
python blender/escenas.py juego galeria obsidiana selva avion adn teo teo_foto # cuadros clave 3D
python tools/lidar.py && python tools/tomas_m.py && python tools/tomas_f.py && python tools/tomas_b.py
node tools/render.mjs                                                          # montaje final
python tools/creditos.py                                                       # referencias, créditos y descripciones
```

`tools/revisa.py` busca saltos y parpadeos en los clips. Sin las tomas renderizadas, `tools/falsos.sh` crea clips grises para revisar el montaje y `tools/fotogramas.mjs` saca fotogramas sueltos.

Las imágenes generadas ya están en `public/img/gen/`. Para repetirlas se usa `tools/genera.py` con el modelo indicado en `data/generadas.json`.

## Logotipo

El emblema de CHRONAX es provisional. Para usar el oficial, sustituye el componente `Emblema` en `src/ui/Marca.tsx`; aparece en el cierre y en la portada.
