# Procedencia y licencias de los recursos

Reel «El maíz. El origen de una civilización» (CHRONAX). Este registro enumera cada recurso que aparece o suena en el video, de dónde viene, con qué licencia se usa y qué tratamiento recibió.

## Fuente documental

Vela, Enrique. 2011. *El maíz. Catálogo visual. Historia, simbolismo, botánica y gastronomía*. Arqueología Mexicana, edición especial 38.

El PDF del catálogo (68 MB en Google Drive) no pudo leerse durante la producción: el archivo no tiene capa de texto y supera el límite de descarga del conector. Por eso:

- la narración y los textos en pantalla son los del guion entregado, sin cambios de contenido (solo se corrigió «Polol Vuh» por «Popol Vuh»);
- las fichas de las piezas (nombre, cultura, fecha, material) proceden de los registros de The Met y de la Library of Congress, no del catálogo;
- no se añadieron fechas, hallazgos ni atributos iconográficos que no estén en el guion o en esos registros.

Conviene cotejar el video con las páginas 10-23, 28-37, 40-47, 56-71 y 72-85 del catálogo antes de publicarlo y, si se desea, sustituir las imágenes por las figuras del catálogo cuando se cuente con permiso.

## Imágenes de museo: The Metropolitan Museum of Art (Open Access, CC0)

Imágenes de dominio público (CC0) descargadas con la API de colecciones de The Met (`tools/descargar_met.py`; fichas completas en `assets-src/met/fichas.json`). Tratamiento: recorte de silueta con rembg (modelo isnet-general-use) y escalado (`tools/preparar_imagenes.py`).

| Escena | Rótulo en pantalla | Registro de The Met | Fecha | Núm. de inventario | Enlace |
|---|---|---|---|---|---|
| 3 | Deidad agrícola con coa · Huasteca | Agricultural deity with digging stick | 900–1521 d.C. | 1978.412.17 | https://www.metmuseum.org/art/collection/search/310473 |
| 3 | Maqueta de casa · Nayarit | House model | 200 a.C.–300 d.C. | 1979.206.359 | https://www.metmuseum.org/art/collection/search/312581 |
| 5 | Vasija con escena mitológica · Maya | Vessel with mythological scene | 600–800 d.C. | 2014.632.1 | https://www.metmuseum.org/art/collection/search/662967 |
| 5 | Silbato con el dios del maíz emergiendo de una flor · Maya | Whistle with the Maize God emerging from a flower | 600–900 d.C. | 1979.206.728 | https://www.metmuseum.org/art/collection/search/312915 |
| 5 | Ornamento de concha con el dios del maíz · Maya | Pair of carved ornaments with the Maize God (se muestra una pieza) | 400–700 d.C. | 1995.489a, b | https://www.metmuseum.org/art/collection/search/317760 |
| 6 | Chicomecóatl · escultura mexica | Chicomecoatl goddess | 1325–1521 d.C. | 00.5.51 | https://www.metmuseum.org/art/collection/search/307644 |

Descargadas y no usadas: 307641, 307633, 307642 (Chicomecóatl) y 314217 (vasija maya).

## Fotografías históricas: Library of Congress

Fotografías con la indicación «No known restrictions on publication» de la Library of Congress (registros en `tools/loc.json`). Tratamiento: recorte del margen del editor y viraje bicromo (sepia) con `tools/preparar_imagenes.py`.

| Escena | Rótulo | Título original | Fecha | Registro |
|---|---|---|---|---|
| 3 | Teotihuacan desde la Pirámide de la Luna | Rich Teotihuacan Valley, from Pyramid of Moon | 1900 | https://www.loc.gov/item/2021637103/ |
| 3 | Teotihuacan desde la Pirámide de la Luna | Pyramid of Sun from Pyramid of Moon, over Avenue of the Dead, San Juan, Teotihuacan | 1906 | https://www.loc.gov/item/2021637112/ |
| 4 | Preparación de tortillas · Aguascalientes | Preparing tortillas in Aguas Calientes, Mexico | entre 1880 y 1897 | https://www.loc.gov/item/2016797072/ |
| 7 | Desgranando maíz · Guadalajara | Natives shelling corn, Guadalajara, Mexico | 1903 | https://www.loc.gov/item/97517716/ |
| 7 | Mercado de tortillas · Guadalupe | Tortilla market, Guadalupe, Mexico | 1900 | https://www.loc.gov/item/2020638539/ |

Descargadas y no usadas: 05738v y 05739v (Teotihuacan, 1883-1884) y 1s33120v (chinampas de Santa Anita, 1900).

## Wikimedia Commons

| Escena | Recurso | Autor | Licencia | Tratamiento |
|---|---|---|---|---|
| 2 | `Maize-teosinte.jpg`: teocintle, híbrido maíz-teocintle y maíz | John Doebley | CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/) | Se separaron los tres ejemplares, se eliminó el fondo rojo y se giraron 90° |

La atribución aparece en pantalla («Foto: John Doebley · CC BY 3.0 (recorte)») y en los créditos finales. Página del archivo: https://commons.wikimedia.org/wiki/File:Maize-teosinte.jpg

Wikimedia limitó las descargas (HTTP 429) durante la producción, así que las imágenes de códices previstas (Centéotl en el Códice Fejérváry-Mayer, Chicomecóatl en el Códice Florentino y otras listadas en `tools/commons.json`) no llegaron a descargarse y no aparecen en el video.

## Cartografía

Natural Earth (dominio público), https://www.naturalearthdata.com: `ne_50m_admin_0_countries`, `ne_10m_admin_1_states_provinces` y `ne_10m_rivers_lake_centerlines`, proyectados y simplificados con `tools/mapa.py`. La ubicación de los sitios (Valle de Tehuacán, Guilá Naquitz y la Cuenca de México) es aproximada y se rotula así.

## Ilustraciones, texturas y marca

Elaboración propia para este proyecto, como SVG en el código: plantas de maíz, esquema teocintle → maíz (rotulado «Reconstrucción esquemática»), lámina de la milpa, olla, comal, mazorcas de colores (rotuladas «Ilustración»), mazorca madura y elote de las fichas de Centéotl y Xilonen (rotulados «Ilustración»), silueta de granos del relato del Popol Vuh y emblema de CHRONAX. Las texturas de papel, tierra y grano se generan con `tools/texturas.py`.

Para Centéotl y Xilonen no se usaron imágenes de las deidades: en lugar de inventar su iconografía, las fichas muestran la etapa del maíz que el guion les asocia.

## Tipografías

Cormorant Garamond, Inter e IBM Plex Mono, con licencia SIL Open Font License 1.1 (textos en `public/fonts/OFL-*.txt`).

## Voz

Narración sintética generada con `edge-tts` (servicio de lectura en voz alta de Microsoft Edge), voz neuronal es-MX-DaliaNeural (`tools/tts.py`). Los términos de ese servicio no autorizan de forma explícita el uso comercial; para una publicación comercial conviene regenerar la pista con Azure Speech (la misma voz, bajo los términos de Azure) o grabar una narradora y reemplazar `audio-src/narracion/`.

## Música y efectos

Partitura original y efectos compuestos para este reel con `tools/mezcla.py`. Los timbres (marimba, arpa, piano de fieltro, contrabajo, cuenco, percusiones, viento, hojas, grillos, fuego, hervor, papel, transiciones) se sintetizan en local con earshot (licencia MIT, sin muestras de terceros; `tools/sonidos.py`, manifiesto en `audio-src/lib/manifest.json`). Los colchones, la flauta de aire y la caída de granos se sintetizan con numpy. No se usó música con derechos de terceros.

## Software

Remotion 4 (React y TypeScript) para la animación y el render; FFmpeg para codificación y medición de sonoridad; rembg para recortes; faster-whisper solo para verificar la pronunciación de la narración. Remotion es gratuito para personas y empresas de hasta tres empleados; una organización mayor necesita licencia de empresa (https://www.remotion.dev/license).
