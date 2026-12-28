# México: un viaje a través de su historia

Documental vertical de CHRONAX sobre la historia de México, del poblamiento a 1994, a partir de *Viaje por la historia de México*, de Luis González y González. Son 32 escenas en cinco actos, con narración de Dalia (es-MX-DaliaNeural), subtítulos, mapas con relieve, reconstrucciones tridimensionales e imágenes de archivo.

## Entregables

| Carpeta o archivo | Contenido |
|---|---|
| `entregables/video/` | Cinco episodios, portada vertical y miniatura 16:9 para YouTube (`node tools/render.mjs miniatura`). El documental completo supera el límite de 100 MB por archivo de GitHub; se genera con `tools/entrega.py maestro` (742 MB) o `publicacion` (385 MB) |
| `entregables/avance/` | Avance vertical de 36 s para TikTok e Instagram, con portada, SRT y textos de publicación |
| `entregables/subtitulos/` | SRT del documental y de cada acto |
| `entregables/descripciones/` | Texto para publicar cada video, con las atribuciones que exigen las licencias CC BY y CC BY-SA |
| `audio-src/narracion/` | Un MP3 por escena y las marcas de tiempo de cada palabra |
| `entregables/audio/` | Pistas separadas de narración, música y efectos, y partitura en MIDI |
| `blender/`, `entregables/modelos/` | Código de las reconstrucciones y archivos .blend con materiales, luces y cámara animada |
| `public/img/`, `public/mapas/` | Imágenes de archivo y capas de los mapas |
| `docs/fuentes.md` | Bibliografía, contraste de datos y criterios de reconstrucción |
| `docs/creditos_imagenes.md` | Autoría, procedencia y licencia de cada imagen |

## Cómo está hecho

1. `tools/narracion.json` guarda el texto de cada escena. `tools/tts.py` genera la voz y `tools/linea_tiempo.py` calcula la duración de las escenas a partir del audio, así que la imagen sigue siempre a la narración.
2. `src/guion.ts` es la lista de tomas. Cada una empieza en la palabra que la motiva.
3. `blender/escenas_*.py` modela las reconstrucciones y las ilumina con Cycles. `tools/camara.py` mueve la cámara entre esas vistas y añade agua, humo, polvo y transiciones de obra.
4. `tools/mapas3d.mjs` dibuja los mapas con React Three Fiber sobre relieve real.
5. `tools/fotos.py` da movimiento y profundidad a las imágenes de archivo sin redibujarlas.
6. `tools/musica.py` compone la partitura, un tema propio que cambia de instrumentación en cada acto. `tools/sonidos.py` y `tools/mezcla.py` preparan los efectos y la mezcla.
7. Remotion compone títulos, cédulas, documentos y subtítulos. FFmpeg codifica en H.264.

## Reproducir el montaje

Hacen falta Node 22, Python 3.11 o posterior, FFmpeg y FluidSynth con el banco MuseScore General.

```bash
npm install
pip install bpy numpy opencv-python-headless numba scipy soundfile OpenEXR edge-tts onnxruntime pillow requests shapely

python tools/tts.py && python tools/linea_tiempo.py      # voz y línea de tiempo
python tools/imagenes.py && python tools/creditos.py     # imágenes y créditos
node tools/exporta.mjs                                   # lista de planos
python blender/escenas_a.py teotihuacan                  # vistas de una reconstrucción
python blender/guarda_modelos.py entregables/modelos      # archivos .blend editables
python tools/camara.py e03_1                             # cuadros de una toma
python tools/profundidad.py modelo.onnx && python tools/fotos.py
python tools/claridad.py                                 # franja que respalda el texto en imágenes claras
MITAD=1 node tools/mapas3d.mjs tomas && python tools/intermedios.py
python tools/musica.py && python tools/sonidos.py && python tools/mezcla.py
node tools/render.mjs tramos                             # imagen completa por tramos
node tools/render.mjs pieza Portadilla out/portadilla_1.mp4 '{"acto":1}'   # una por acto
node tools/render.mjs pieza Salida out/salida.mp4
python tools/entrega.py maestro && python tools/entrega.py episodio && python tools/entrega.py audio
```

Los cuadros intermedios quedan en `cache/` y `public/cache/`, fuera del repositorio porque pesan varios gigabytes. `npm run studio` abre el proyecto en Remotion cuando ya existen.

## Avance para redes

`tools/avance.json` contiene el texto, los cortes de subtítulo y las palabras resaltadas. `src/Avance.tsx` coloca cada toma en la palabra que la motiva. `public/img/nebel_grande.jpg` es la litografía `nebel_plaza` de los créditos, a mayor resolución.

```bash
python tools/avance_voz.py                               # voz, tiempos y SRT
node tools/render.mjs cortes                             # cortes de imagen para la mezcla
(cd tools && python avance_audio.py)                     # música y efectos
node tools/render.mjs pieza Avance out/avance.mp4
python tools/entrega.py avance
```

## Cambiar el logotipo

El cierre usa un rótulo tipográfico definido en `src/components/Marca.tsx`. Para poner el logotipo de CHRONAX, coloca el archivo en `public/` y sustituye el contenido de ese componente.

## Regenerar la voz con Azure

La narración se generó con Edge TTS, que da acceso a la misma voz de Microsoft sin clave, pero no concede de forma expresa derechos de uso comercial. Si el video se va a monetizar conviene regenerarla con una suscripción propia de Azure Speech:

```bash
pip install azure-cognitiveservices-speech
AZURE_SPEECH_KEY=… AZURE_SPEECH_REGION=eastus python tools/tts_azure.py -3% -1%
```

El script respeta la voz, el ritmo de −3 %, el tono de −1 % y el volumen sin cambio. No se ha probado contra el servicio porque durante la producción no había clave.
