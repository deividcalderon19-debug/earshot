# El arte mesoamericano: imágenes, poder y cosmovisión

Reel documental vertical para Chronax (1080 × 1920, 30 fps, 1 min 44 s), hecho con Remotion y Three.js a partir del capítulo «El arte», de Esther Pasztory.

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/chronax-arte-mesoamericano.mp4` | Video final: H.264, BT.709, AAC 256 kb/s, −14 LUFS |
| `entregables/chronax-arte-mesoamericano.srt` | Subtítulos por separado (ya van incrustados en el video) |
| `entregables/portada.png` | Portada; el título queda dentro del recorte 3:4 del perfil |
| `entregables/descripcion.txt` | Texto para la publicación, con créditos |
| `CREDITOS.md` | Licencias, procedencia de cada imagen y modelo, bibliografía y notas |

## Cómo se arma

La duración de las escenas sale de la narración. `tools/linea_tiempo.py` lee los tiempos de cada palabra y escribe `src/data/timeline.json`; los cortes, rótulos y efectos se anclan a palabras concretas con `dice(escena, palabra)`. Si cambia la voz, todo se vuelve a ajustar.

```
data/                guion, fichas de fotografías y modelos
src/mundo/           motor 3D (profundidad de campo, resplandor, gradación) y vistas por escena
src/mundo/planos.ts  orden de los planos y sus fundidos
src/data/etiquetas.ts  identificación y crédito de cada obra en pantalla
src/ui/              título, rótulos, subtítulos y cierre
tools/               voz, tiempos, texturas, esculturas, mapa, sonido y render
```

## Uso

```bash
npm install
npm run studio        # vista previa
npm run borrador      # video completo a media resolución
npm run render        # render final por tramos; si se interrumpe, continúa donde se quedó
npm run portada
```

Sin tarjeta gráfica, el render final tarda más de una hora. Con GPU, `GL=angle npm run render`.

Para rehacer el sonido hacen falta Python 3 con NumPy, SciPy y soundfile, y el paquete earshot de este repositorio: `python3 tools/sonidos.py && npm run audio`. La voz se regenera con `python3 tools/tts.py` seguido de `python3 tools/linea_tiempo.py`.

Las fotografías originales y los escaneos sin simplificar no se incluyen por su peso. `tools/fotos.py` vuelve a descargar las primeras; los enlaces de los modelos están en `CREDITOS.md`.
