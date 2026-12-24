# Procedencia y licencias de los recursos

Reel «Cerámica prehispánica: las historias que guarda el barro» (Chronax). Aquí consta cada recurso que aparece o suena en el video, de dónde viene y con qué licencia se usa. Los datos arqueológicos y la referencia de cada modelo están en `docs/fuentes.md`.

## Fuente bibliográfica

Fundación Cultural Armella Spitalier. 2008. *Documentos en barro. Artesanía prehispánica*. Cacciani, México.

El PDF no incluye una licencia que autorice reproducir sus fotografías, así que el video no las usa como imagen. Sirvieron de referencia para los modelos digitales, que van etiquetados como tales. Las fotografías que aparecen son de museos que las publican en dominio público.

## Fotografías

Colección en línea de The Metropolitan Museum of Art, Open Access (CC0 1.0). Nombre, procedencia y fecha en pantalla siguen el registro del museo, traducidos.

| Escena | Rótulo en pantalla | Registro de The Met | Inventario | Enlace |
|---|---|---|---|---|
| 2 | Tecomate · Olmeca, 1250–800 a. C. | Tecomate | 1989.314.17 | https://www.metmuseum.org/art/collection/search/316301 |
| 2 | Cajete trípode · Veracruz, 600–1100 d. C. | Tripod bowl, Classic Veracruz | 1998.525 | https://www.metmuseum.org/art/collection/search/317936 |
| 2 | Plato con incisiones · Olmeca, siglos IX–VI a. C. | Incised plate | 1979.205.1 | https://www.metmuseum.org/art/collection/search/312156 |
| 2 | Figura sonriente · Veracruz, 600–1000 d. C. | Smiling figure | 1979.206.1211 | https://www.metmuseum.org/art/collection/search/313386 |
| 2 | Urna efigie · Zapoteca, Oaxaca, 350–600 d. C. | Effigy urn | 2014.632.2 | https://www.metmuseum.org/art/collection/search/319468 |
| 4 | Vaso trípode · Teotihuacán, 350–450 d. C. | Tripod vessel | 1979.206.364 | https://www.metmuseum.org/art/collection/search/312586 |
| 4 | Cuenco con forma de zopilote · Isla de Sacrificios, Veracruz, siglos XIII–XV | Vulture bowl | 1978.412.81 | https://www.metmuseum.org/art/collection/search/310533 |
| 4 | Jarra con vertedera · Monte Albán, siglos III–I a. C. | Spouted jar | 1979.206.947 | https://www.metmuseum.org/art/collection/search/313145 |
| 6 | Botella con escena ritual · Nayarit, 1400–1500 d. C. (entera y detalle) | Bottle with ritual scene | 1992.3 | https://www.metmuseum.org/art/collection/search/316710 |
| 6 | Escenas del juego de pelota · Centro de Veracruz, 500–900 d. C. | Lidded bowl with ballgame scenes | 2002.458a, b | https://www.metmuseum.org/art/collection/search/319009 |
| 6 | Motivos geométricos · Isla de Sacrificios, Veracruz, siglos IX–XV | Pedestal bowl | 00.5.1328 | https://www.metmuseum.org/art/collection/search/307755 |
| 8 | Recipientes para pigmentos · Teotihuacán, 300–800 d. C. | Grouped pigment jars | 2018.868 | https://www.metmuseum.org/art/collection/search/318444 |
| 8 | Xantil, sahumador con deidad · Valle de Tehuacán, 1200–1521 d. C. | Xantil (deity censer), Eastern Nahua | 1978.412.10 | https://www.metmuseum.org/art/collection/search/309861 |
| 8 | Jugador de pelota · Nopiloa, Veracruz, siglos VII–X | Ball player | 1989.28 | https://www.metmuseum.org/art/collection/search/316267 |

Wikimedia Commons:

| Escena | Rótulo en pantalla | Pieza | Foto y licencia |
|---|---|---|---|
| 6 | Vasija del dios de la lluvia · Estilo mixteco, El Chanal, Colima, 1100–1400 d. C. | Rain God Vessel, Kimbell Art Museum, APx 1974.02 | Usuario FA2010, liberada al dominio público. https://commons.wikimedia.org/wiki/File:Mixtec_Rain_God_Vessel_Kimbell.jpg |

Tratamiento: se retiró el fondo con rembg (`tools/recortar.py`) y se añadieron fondo, sombra y un degradado de luz. Las piezas no se retocaron. Las etiquetas «Fotografía original» y «Fotografías originales» se refieren a la imagen de la pieza, no al fondo.

El museo identifica la vasija de El Chanal como dios de la lluvia. En pantalla se conserva ese nombre; el de Tláloc se usa para la efigie modelada a partir de la pieza 25 del libro.

## Cartografía

- Relieve: Terrain Tiles, conjunto de datos abiertos en AWS (https://registry.opendata.aws/terrain-tiles/). Atribución requerida: datos de México de INEGI, *Continental relief*, 2016; ETOPO1 de la NOAA; GMTED2010 y SRTM por cortesía del U.S. Geological Survey.
- Límites estatales: Natural Earth, dominio público (https://www.naturalearthdata.com).

## Modelos y texturas

Vasijas, tepalcates, figurilla, moldes, relieve y texturas de barro: elaboración propia por código (`tools/vasijas.py`, `tools/figurilla.py`, `tools/relieve.py`, `tools/arcilla.py`). Las manos parten de la malla base y el esqueleto de MakeHuman, publicados con licencia CC0 (http://www.makehumancommunity.org), con poses y materiales propios (`tools/manos.py`).

El emblema y los elementos de marca de Chronax que aparecen en el reel también son de elaboración propia para esta serie.

## Voz

Voz sintética es-MX-DaliaNeural, de Microsoft, generada con el servicio de lectura en voz alta de Edge mediante el paquete `edge-tts` (`tools/tts.py`). Es la misma voz que ofrece Azure Speech. Las condiciones de ese servicio no autorizan de forma expresa el uso comercial; si el reel se va a monetizar, conviene regenerar la narración con una suscripción de Azure (`tools/tts_azure.py`).

## Música y efectos

Partitura original generada por código en `tools/mezcla.py`. Las notas de instrumento y los efectos se sintetizan con earshot, incluido en este repositorio; el diseño que produjo cada sonido consta en `audio-src/lib/manifest.json`. La música es una composición contemporánea: no reconstruye música prehispánica. El sonido de olla percutida, los choques de tepalcates, la flauta y los colchones de cuerdas son síntesis propia.

## Tipografías

Cormorant Garamond, Inter e IBM Plex Mono, con licencia SIL Open Font License 1.1 (textos en `public/fonts/OFL-*.txt`).

## Software

Remotion es gratuito para personas y organizaciones de hasta tres empleados; las empresas mayores necesitan licencia (https://remotion.dev/license). React y Three.js usan licencia MIT.
