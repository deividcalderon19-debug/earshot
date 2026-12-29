# Créditos y licencias

Reel «La arqueología detrás del fútbol mexicano», Chronax. Este archivo lo genera `tools/registro.py`; la misma información está en formato de tabla en [docs/registro.csv](docs/registro.csv).

## Fotografías

Proceden de Wikimedia Commons. El «relieve estimado» desplaza ligeramente la foto según una profundidad calculada, para que la cámara pueda moverse. Ninguna imagen se generó con inteligencia artificial.

| Escena | Imagen | Autor | Licencia | Tratamiento | Archivo |
|---|---|---|---|---|---|
{{FOTOS}}

## Modelos 3D de terceros

Publicados en Sketchfab y obtenidos del conjunto Objaverse. Se simplificaron las mallas, se ajustaron materiales y se cambió la iluminación.

| Escena | Qué es | Autor | Licencia | Modelo |
|---|---|---|---|---|
{{MODELOS}}

## Mapa

El relieve procede de [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen, AWS Open Data), con la altura exagerada. Las seis regiones son zonas de luz aproximadas y no marcan fronteras culturales.

## Recreaciones propias

| Escena | Recreación | Base |
|---|---|---|
| 1, 3 y 7 | Camiseta de 1998 en 3D | Fotografía de la prenda original. La parte inferior izquierda está tapada por otra prenda en la foto y se completó con el lado visible |
| 3 y 7 | Dorso de la camiseta de 2026 en 3D | Fotografía de un aficionado. Se retiró una estampa religiosa que llevaba prendida en la espalda |
| 2 y 8 | Cancha mesoamericana y jugadores | Modelo genérico con planta en forma de I; no corresponde a un sitio concreto |
| 4 | Camiseta con el mural de la Biblioteca Central | Esquema propio con la fotografía del mural. No copia el uniforme de Nike y no lleva escudo |
| 4 | Camiseta con grecas | Esquema propio. No copia el uniforme de Silver Sport y no lleva escudo |
| 5 y 8 | Estadio Azteca y su construcción | Modelo propio, simplificado |
| 6 | Balón Azteca de 1986 | Textura obtenida de una fotografía de un balón original; la cara oculta se completó por simetría |
| 6 y 7 | Balón Loxus | Esquema a partir de las descripciones publicadas |
| 6 | Marcador del juego de pelota | Modelo propio con textura de una fotografía del anillo de Chichén Itzá |
| 7 y 8 | Balón clásico | Balón genérico de pentágonos y hexágonos, sin marca |

El emblema de Chronax es el de los reels anteriores del canal; no se recibió un archivo de logotipo.

## Sonido

- Voz: es-MX-DaliaNeural, sintética, generada con el servicio en línea de Microsoft Edge.
- Música: original, escrita para este video en `tools/musica.py`. No cita himnos, cánticos ni temas de transmisiones deportivas.
- Instrumentos de la música: banco MuseScore General (licencia MIT), con FluidSynth, y sintetizadores propios.
- Efectos, público y silbatos: paquete earshot de este repositorio, síntesis local. No hay grabaciones de estadio.
- Tipografías: Cormorant Garamond e Inter (SIL Open Font License).

## Licencias «compartir igual», marcas y patrimonio

Varias fotografías son CC BY-SA. Hay que reconocer la autoría, indicar los cambios y publicar con la misma licencia las obras derivadas de esas imágenes. Aquí aparecen identificadas dentro de una obra más amplia; quien extraiga fotogramas debe respetar la licencia de cada una.

Una licencia libre cubre la fotografía. No cubre los escudos, las marcas ni los diseños de uniformes que aparecen en ella, ni los derechos de imagen de las personas retratadas, y tampoco implica su respaldo. Los murales de Juan O'Gorman y Diego Rivera pueden tener derechos propios, aparte de los de la fotografía. Los monumentos arqueológicos son patrimonio de la nación: para usos comerciales de su imagen, el INAH puede exigir permiso aunque la foto o el escaneo tengan licencia libre.

La bibliografía y las decisiones de contenido están en [docs/fuentes.md](docs/fuentes.md).
