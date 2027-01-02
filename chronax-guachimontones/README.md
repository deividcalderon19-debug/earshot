# ¿Había voladores en Guachimontones?

Reel documental vertical de CHRONAX: 1080 × 1920, 30 cuadros por segundo, H.264 y AAC a 48 kHz.

El video es un **borrador** y no se guarda en el repositorio, porque está pendiente de revisión privada. `python scripts/montaje.py` lo vuelve a generar. La voz es es-MX-DaliaNeural, obtenida del lector de Microsoft Edge porque no había clave de Azure. El nombre `guachimontones_chronax.mp4` queda reservado para la versión con Azure Speech.

## Terminar con la voz de Azure

Con la clave y la región en el entorno, un solo comando sintetiza las ocho escenas, recalcula tiempos y SRT, rehace música, efectos y mezcla, y escribe el video final:

```bash
export AZURE_SPEECH_KEY="…"
export AZURE_SPEECH_REGION="…"
bash scripts/reanuda_dalia.sh
```

Si la red está restringida, hay que permitir `<región>.tts.speech.microsoft.com`. El guion lee las dos variables y no las escribe en ningún archivo.

No hace falta repetir el 3D: las tomas ya renderizadas están en `tomas3d/`. El montaje enlaza la imagen con la nueva locución por frases y palabras clave, así que los cortes se mueven con la voz. Al terminar quedan `entregables/guachimontones_chronax.mp4`, `entregables/narracion_dalia.wav` y `entregables/subtitulos.srt` nuevos.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/guachimontones_chronax_BORRADOR_voz_edge.mp4` | Reel completo, pendiente de la voz de Azure |
| `entregables/narracion_dalia_BORRADOR_edge.wav` | Narración sola del borrador, 48 kHz y 24 bits |
| `entregables/subtitulos.srt` | Subtítulos sincronizados por palabra |
| `entregables/guion.txt` | Guion por escenas con tiempos |
| `entregables/fuentes_y_creditos.md` | Fuentes, licencias, créditos para publicar y límites de la reconstrucción |
| `entregables/portada.jpg` | Portada vertical |
| `guion/ssml/escena_1.ssml` a `escena_8.ssml` | SSML de cada escena |
| `modelos/*.blend` | Proyecto de Blender: Círculo 2, corte del altar y los dos mapas |
| `fotografias/` | Fotografías usadas y fichas de Commons |

## Renderizar desde cero

Requiere Python 3.13, FFmpeg con libx264 y unos 16 GB de memoria. Blender se usa como módulo de Python (`bpy`), sin instalarlo aparte.

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/datos_geo.py occidente                  # relieve y límites (ya incluidos en datos/)
python scripts/texturas.py                             # texturas propias
python scripts/pieza.py                                # recorte y fondo de la pieza de Yale
bash scripts/render_3d.sh                              # tomas 3D; se puede interrumpir y reanudar
python scripts/narracion.py --motor edge               # o --motor azure
python scripts/musica.py && python scripts/efectos.py && python scripts/mezcla.py
python scripts/montaje.py
```

En cuatro núcleos sin tarjeta gráfica, el 3D tarda alrededor de dos horas.

Para revisar sin codificar todo:

```bash
python scripts/montaje.py --hoja 2,24,40,65 --salida hoja.jpg   # hoja de contacto
python scripts/montaje.py --desde 45 --hasta 52                 # rehace solo ese tramo
python blender/tomas.py --toma corte --cuadros 120 --escala 50 --salida prueba
```

## Cómo está organizado

- `guion/guion.json` guarda las frases y las pausas. `guion/subtitulos.txt` define los cortes de los subtítulos.
- `scripts/plan.py` tiene los tiempos de cada toma y el enlace entre la voz y la imagen.
- `scripts/montaje.py` compone los planos; `scripts/rotulos.py` dibuja rótulos, realces y medidas.
- `scripts/geometria.py` contiene las medidas del Círculo 2 y del Juego de Pelota 1, en metros. La usan Blender y los rótulos.
- `blender/sitio.py` construye el modelo, `blender/tomas.py` mueve la cámara y `blender/mapa.py` hace los mapas.
