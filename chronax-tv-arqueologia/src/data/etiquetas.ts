// Identificación de lo que se ve: qué es, de dónde viene, quién lo registró y si es archivo o recreación.
import { dice } from "../lib/tiempo";
import { PLANOS } from "../mundo/planos";

export type Etiqueta = { ini: number; fin: number; epoca?: string; nombre?: string; lugar?: string; credito?: string; nota?: string };
const P = (id: string) => { const p = PLANOS.find((x) => x.id === id); if (!p) throw new Error(`Plano desconocido: ${id}`); return p; };
const plano = (id: string, e: Omit<Etiqueta, "ini" | "fin">, a = 0.14, b = -0.04): Etiqueta => ({ ini: P(id).ini + a, fin: P(id).fin + b, ...e });
const d = dice, REC = "Recreación digital", HIP = "Reconstrucción hipotética", ARC = "Fotografía de archivo";

export const ETIQUETAS: Etiqueta[] = [
  plano("camara64", { epoca: "Televisión en blanco y negro", nombre: "1964", nota: REC }, 0.2),
  plano("origen", { epoca: ARC, nombre: "El monolito en su lugar de origen", lugar: "Coatlinchán, Estado de México, 1934", credito: "Ola Apenes, CC0 · Sigvald Linné, dominio público" }),
  plano("maniobra", { epoca: "16 de abril de 1964", nombre: "El traslado de Tláloc", lugar: "Unas 168 toneladas y siete metros de altura", nota: REC }),
  plano("recorrido", { epoca: "De Coatlinchán a Chapultepec", nombre: "La ruta del monolito", nota: "Recorrido esquemático" }),
  plano("llegada", { epoca: "Llegada a la capital, de noche", nombre: "Museo Nacional de Antropología", nota: REC }),
  plano("enPantalla", { epoca: ARC, nombre: "El monolito frente al museo", lugar: "Marzo de 1974", credito: "Fotografías: Infrogmation, CC BY-SA 4.0, en blanco y negro" }),
  plano("calle78", { epoca: "21 de febrero", nombre: "1978", lugar: "Guatemala y Argentina, Centro Histórico", nota: REC }, 0.2),
  plano("corte", { epoca: "Corte estratigráfico", nombre: "El descubrimiento de la Coyolxauhqui", nota: "Esquema sin escala · Escaneo 3D del monolito" }),
  plano("archivo78", { epoca: ARC, nombre: "Coyolxauhqui, 28 de febrero de 1978", credito: "Museo Archivo de la Fotografía, Gobierno CDMX, CC0" }),
  plano("cobertura", { epoca: "Prensa y televisión, 1978", nombre: "El hallazgo llega al público", credito: "Fotografías: Museo Archivo de la Fotografía, CC0", nota: REC }),
  plano("hipotesis", { epoca: "Proyecto Templo Mayor", nombre: "Del vestigio a la hipótesis", nota: HIP }),
  plano("matos", { epoca: "Director del Proyecto Templo Mayor", nombre: "Eduardo Matos Moctezuma", credito: "Secretaría de Cultura CDMX, 2013, CC BY-SA 2.0 · Fondo: Gary Todd, CC0" }),
  plano("relevo", { epoca: "La arqueología en la ficción", nombre: "De los setenta a los noventa", nota: REC }, 0.2),
  plano("telenovela", { epoca: "Televisa, 1993", nombre: "Entre la vida y la muerte", nota: "Tarjeta tipográfica, sin imágenes de la producción" }),
  plano("ficcion", { epoca: "Arqueología y ficción televisiva", nombre: "El arqueólogo de aventura", lugar: "Personaje a cargo de Fernando Ciangherotti", nota: "Escena alusiva, no reproduce la telenovela" }),
  plano("contraste", { epoca: "Arriba, la ficción", nombre: "Abajo, el trabajo de campo", lugar: "Retícula, registro, estratos y materiales", nota: REC }),
  plano("contexto", { epoca: "Saqueo arqueológico", nombre: "Sin contexto se pierde información", nota: "Escaneo 3D de una reproducción, escena ilustrativa" }),
  plano("galeria", { epoca: "Canal Once, Canal 22 y TV UNAM", nombre: "Televisión cultural", nota: "Tarjetas propias, no son fotogramas" }, 0.2),
  plano("mapaSitios", { epoca: "Sitios arqueológicos", nombre: "Un país en pantalla", credito: "Relieve: Terrain Tiles, AWS Open Data" }),
  plano("sitios", { epoca: "Antiguas ciudades", credito: "B. Mücke, L. bernardo, Nosferattus, A. Zwegers, Anagoria y Mariordo · CC" }),
  plano("cosmovision", { epoca: "Cosmovisiones mesoamericanas", nombre: "Piedra del Sol", nota: "Escaneo 3D del monolito mexica" }),
  plano("conservacion", { epoca: "Conservación del patrimonio", nombre: "Limpieza de la Coyolxauhqui, 1978", credito: "Museo Archivo de la Fotografía, Gobierno CDMX, CC0" }),
  plano("estudio", { epoca: "Divulgación arqueológica infantil", nombre: "Arqueólogos en apuros", credito: "Imagen en pantalla: Gary Todd, CC0", nota: "Tarjeta propia y foro recreado" }, 0.2),
  plano("credito", { epoca: "Un proyecto del INAH", nota: "Créditos según INAH y UNESCO" }),
  plano("reporteros", { epoca: "Niñas y niños reporteros", nombre: "Las preguntas las hacen ellos", nota: "Escena recreada, no es un episodio" }),
  plano("mercado", { epoca: "Tema de la serie", nombre: "El mercado de Tlatelolco", nota: HIP }),
  plano("vivienda", { epoca: "Tema de la serie", nombre: "La vida cotidiana en Teotihuacan", nota: HIP }),
  plano("tumba", { epoca: "Tema de la serie", nombre: "La tumba de la Reina Roja", lugar: "UNESCO colaboró en tres capítulos, 2023", nota: "Palenque · Reconstrucción hipotética" }),
  plano("visita", { epoca: "Museo del Templo Mayor", nombre: "Curiosidad", credito: "Fotografía: Ehécatl Cabrera, 2024, CC BY-SA 4.0" }),
  plano("nina", { epoca: "Las nuevas generaciones", nota: "Recreación digital · Escaneo de máscara teotihuacana" }),
  plano("constelacion", { epoca: "Sesenta años de pantallas", nota: "Montaje con fotografías y tarjetas propias" }, 0.2),
  plano("encuadre", { epoca: "Toda imagen es una selección", nombre: "Lo que queda fuera del cuadro", credito: "Fotografía: Museo Archivo de la Fotografía, 1978, CC0" }),
  plano("flujo", { epoca: "Del hallazgo al público", nota: "Esquema" }),
  { ini: P("presente").ini + 0.1, fin: d("s7", "sociedades") - 0.45, epoca: "El estereotipo", nombre: "Un pasado inmóvil", credito: "Diorama de museo, fotografía de Gary Todd, CC0" },
  { ini: d("s7", "sociedades") - 0.35, fin: P("presente").fin - 0.04, epoca: "Pueblos indígenas, hoy", nombre: "Sociedades vivas", credito: "E. Cabrera, 2022 · Curtismayfieldlives, 2024 · E. Ruiz, 2021 · CC BY-SA 4.0" },
  plano("trabajo", { epoca: "El trabajo arqueológico", nombre: "1932 y 1978", credito: "Sigvald Linné, CC0 · Museo Archivo de la Fotografía, CC0" }),
  plano("metamorfosis", { epoca: "De la televisión a las redes", nota: "Publicaciones de ejemplo" }, 0.2),
  { ini: P("ciudades").ini + 0.14, fin: d("s8", "también") - 0.15, epoca: "Recinto sagrado", nombre: "Tenochtitlan", nota: HIP },
  { ini: d("s8", "también") - 0.05, fin: P("ciudades").fin - 0.04, epoca: "El mismo lugar", nombre: "Ciudad de México, hoy", nota: "Volumetría esquemática" },
];
