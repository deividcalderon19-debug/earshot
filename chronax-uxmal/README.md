# Uxmal. La ciudad que guardaba la lluvia

Código y materiales del reel documental de CHRONAX sobre Uxmal: 1080 x 1920, 30 cuadros por segundo, H.264, 105 segundos.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/uxmal_chronax.mp4` | Reel terminado, con subtítulos incrustados |
| `entregables/dalia_uxmal.wav` | Narración sola, 48 kHz y 24 bits |
| `entregables/uxmal.srt` | Subtítulos sincronizados |
| `entregables/guion.txt` | Guion por escenas |
| `entregables/fuentes.md` | Fuentes, licencias y qué es hipótesis en cada modelo |
| `entregables/creditos_para_publicar.txt` | Texto para TikTok e Instagram |
| `modelos/` | Escenas de Blender (`.blend`, con sus texturas en `modelos/texturas`) y versiones `.glb` para visores web. Los GLB llevan materiales simplificados y no incluyen la vegetación; los dos mapas usan compresión Draco |
| `fotografias/` | Fotografías de Wikimedia Commons usadas y de referencia |

## Renderizar de nuevo

Se necesita Python 3.13, FFmpeg con libx264 y unos 16 GB de memoria. No hace falta instalar Blender: se usa como módulo de Python. El 3D está pensado para CPU.

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/datos_geo.py            # relieve e imagen satelital (ya incluidos en datos/)
python scripts/texturas.py             # texturas de piedra, estuco y cielo
python scripts/sim_agua.py escorrentia
python scripts/sim_agua.py chorro
python scripts/sim_agua.py malla 0 250 # superficies del chorro
PY=python scripts/render_3d.sh         # tomas 3D; se puede interrumpir y reanudar

python scripts/narracion.py            # WAV, SRT y tiempos de cada palabra
python scripts/musica.py
python scripts/efectos.py
python scripts/mezcla.py
python scripts/profundidad.py          # mapas de profundidad de las fotos
python scripts/montaje.py              # entregables/uxmal_chronax.mp4
```

En una máquina de cuatro núcleos, el 3D tarda unas tres horas y el montaje, unos quince minutos.

Para revisar sin codificar todo el video:

```bash
python scripts/montaje.py --hoja 2,24,40,65 --salida hoja.jpg   # hoja de contacto
python scripts/montaje.py --desde 63 --hasta 68                 # rehace solo ese tramo
python blender/adivino.py --toma b --cuadros 90 --muestras 8 --escala 50 --salida prueba.png
```

Los tiempos de cada plano están en `scripts/plan.py` y los de la voz, al principio de `scripts/narracion.py`.

## Narración con Azure

El audio incluido usa la voz es-MX-DaliaNeural a través del lector de Edge, porque no había clave de Azure. Para generarlo con Azure AI Speech y SSML:

```bash
pip install azure-cognitiveservices-speech
export AZURE_SPEECH_KEY=...  AZURE_SPEECH_REGION=...
python scripts/tts_azure.py
python scripts/narracion.py --sin-correccion
python scripts/mezcla.py && python scripts/montaje.py
```

`scripts/tts_azure.py --solo-ssml` escribe `guion/narracion.ssml` sin llamar al servicio. Las pausas del SSML pueden cambiar la duración de cada escena. Si una frase se sale de su espacio, hay que mover los inicios en `narracion.py` y `plan.py`. El guion de Azure no se ha probado contra el servicio.

## Cómo está hecho

- **Agua.** La lámina que corre por la captación se resuelve con ecuaciones de aguas someras; el chorro, con partículas MLS-MPM (Taichi), y su superficie, con splashsurf. El nivel de la cisterna sale del volumen real de la cámara modelada, y las ondas del depósito siguen la relación de dispersión de ondas de gravedad.
- **Cámara lenta.** Las tomas 3D se calculan a 15 cuadros por segundo y `interpola.py` obtiene los intermedios por flujo óptico. La gota y los tramos con movimiento rápido se calculan a 30.
- **Fotografías.** Se mueven en 2,5D con un mapa de profundidad estimado. No se agregan ni se quitan elementos, salvo la lluvia indicada en `fuentes.md`.
- **Rótulos.** Blender exporta a `render/<toma>/marcas.json` la posición de cada elemento y el montaje ancla ahí las etiquetas.
- **Sonido.** Música y efectos se sintetizan con NumPy. La mezcla baja el fondo mientras habla Dalia y queda en -14 LUFS.

## Licencias

Cada fotografía conserva la suya (ver `entregables/fuentes.md`). Las que son BY-SA obligan a compartir las versiones editadas con la misma licencia. Cormorant Garamond e Inter se distribuyen con SIL Open Font License.
