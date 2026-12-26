// Identificación de lo que se ve: qué es, de dónde viene, quién lo registró y si es original o recreación.
import { dice, esc } from "../lib/tiempo";
import { PLANOS } from "../mundo/planos";

export type Etiqueta = { ini: number; fin: number; epoca?: string; nombre?: string; lugar?: string; credito?: string; nota?: string };
const P = (id: string) => { const p = PLANOS.find((x) => x.id === id); if (!p) throw new Error(`Plano desconocido: ${id}`); return p; };
const plano = (id: string, e: Omit<Etiqueta, "ini" | "fin">, a = 0.14, b = -0.04): Etiqueta => ({ ini: P(id).ini + a, fin: P(id).fin + b, ...e });
const d = dice, im = P("imagenes").ini, co = P("compositores").ini, pl = P("plastica").ini, ob = P("obras").ini, ba = P("bellasArtes").ini, ce = P("cemican").ini, vi = P("vitrinaEscena").ini;
const REC = "Recreación digital", WAC = "Fotos: Andreas Lawen, Fotandi, CC BY-SA 4.0";

const SEIS = [["Tambor vertical", "Huéhuetl", "Malinalco, Estado de México", "Volumen digital a partir de una foto de Á. de la Paz Franco, CC0"], ["Tambor de lengüetas", "Teponaztli", "Madera tallada", "Escaneo 3D: albertosotov, CC BY"], ["Aerófono globular", "Ocarina", "Silbato figurilla maya, Campeche, 600-900", "Escaneo 3D: B. Fischer, CC BY"], ["Aerófono de tubo", "Flauta", "Barro, pieza moderna", "Escaneo 3D: F. Bertrand, CC BY"], ["Sonajeros de metal", "Cascabeles", "Cobre", "Recreación digital"], ["Aerófono de concha", "Trompeta de caracol", "Concha marina", "Escaneo 3D: jblock, CC BY"]];

export const ETIQUETAS: Etiqueta[] = [
  plano("mapaRegiones", { epoca: "Mesoamérica", nombre: "Regiones y tradiciones", nota: "Áreas aproximadas, sin fronteras fijas" }, 0.35),
  { ini: im + 0.2, fin: d("s2", "celebraciones") - 0.1, epoca: "Bonampak, Chiapas", nombre: "Músicos en un mural maya", lugar: "Finales del siglo VIII", credito: "Fotografía original: Arian Zwegers, CC BY 2.0" },
  { ini: d("s2", "celebraciones") + 0.1, fin: d("s2", "prácticas") - 0.15, epoca: "Códice Florentino, siglo XVI", nombre: "Huéhuetl y teponaztli", credito: "Imagen original: dominio público" },
  { ini: d("s2", "prácticas") + 0.05, fin: P("imagenes").fin, epoca: "Colima, Jalisco, Veracruz, área maya", nombre: "Objetos de barro", credito: "Fotografías originales: The Met, CC0" },
  ...["huéhuetls", "teponaztlis", "ocarinas", "flautas", "cascabeles", "trompetas"].map((p, i, a): Etiqueta => { const x = SEIS[i]; return { ini: d("s2", p) + (i === 5 ? 0.1 : -0.12), fin: i < 5 ? d("s2", a[i + 1]) + (i === 4 ? 0.02 : -0.2) : P("rueda").fin, epoca: x[0], nombre: x[1], lugar: x[2], credito: x[3] }; }),
  plano("excavacion", { epoca: "Arqueología experimental", nombre: "Registro en campo", nota: `${REC} de una excavación` }, 0.25),
  plano("escaneo", { epoca: "Arqueomusicología", nombre: "Forma y acústica", lugar: "Flauta de barro", credito: "Modelo 3D: F. Bertrand, CC BY", nota: "Espectro ilustrativo" }),
  plano("replica", { epoca: "Comparar para experimentar", nombre: "Original y pieza sonora actual", credito: "Foto: The Met, CC0 · Modelo: F. Bertrand, CC BY" }),
  { ini: co + 0.3, fin: d("s4", "Carlos") - 0.25, epoca: "Secretario de Educación, 1921-1924", nombre: "José Vasconcelos", credito: "Fotografía original, ca. 1920: dominio público" },
  { ini: d("s4", "Carlos") - 0.1, fin: d("s4", "Silvestre") + 0.05, epoca: "Compositor", nombre: "Carlos Chávez", credito: "Foto: Carl Van Vechten, 1937, dominio público" },
  { ini: d("s4", "Silvestre") + 0.2, fin: pl - 0.05, epoca: "Compositor", nombre: "Silvestre Revueltas", credito: "Foto: autor desconocido, CC BY-SA 3.0" },
  { ini: pl + 0.12, fin: pl + 1.7, epoca: "Saturnino Herrán, 1917", nombre: "El flechador", credito: "Obra original: dominio público" },
  { ini: pl + 1.85, fin: ob - 0.02, epoca: "Juan O’Gorman, Ciudad Universitaria", nombre: "Mural de la Biblioteca Central", credito: "Foto: Ritmodelalluvia, CC0" },
  { ini: ob + 0.3, fin: d("s4", "La") - 0.05, epoca: "Carlos Chávez, 1935-1936", nombre: "Sinfonía india" },
  { ini: d("s4", "La") + 0.08, fin: ba - 0.05, epoca: "Silvestre Revueltas, 1939", nombre: "La noche de los mayas", lugar: "Música para la película de Chano Urueta", nota: "Nacionalismo musical, no música prehispánica" },
  { ini: ba + 0.15, fin: d("s4", "una") + 0.15, epoca: "Teatro Nacional, 1928", nombre: "Bellas Artes en obra", credito: "Foto original: Gobierno CDMX, MAF, CC0" },
  { ini: d("s4", "una") + 0.45, fin: P("bellasArtes").fin - 0.05, epoca: "Inaugurado en 1934", nombre: "Palacio de Bellas Artes", credito: "Escaneo 3D: Jiaming Sun, CC BY · color añadido" },
  plano("mapaUruapan", { epoca: "Tierra natal de Jorge Reyes", nombre: "Uruapan, Michoacán" }, 0.6),
  plano("reyes", { epoca: "Uruapan, 1952 - Ciudad de México, 2009", nombre: "Jorge Reyes", credito: "Foto: Tilemy Santiago Gómez, CC BY-SA 4.0" }),
  plano("estudio", { epoca: "Sonido electrónico y acústico", nombre: "Estudio imaginado", nota: `${REC}, no es su estudio real` }, 0.25),
  plano("piedraSonora", { epoca: "Rock progresivo", nombre: "Chac Mool", lugar: "Nadie en especial, 1980 · Sueños de metal, 1981", nota: "Modelo basado en esculturas de Chichén Itzá" }),
  plano("experiencia", { epoca: "Música nueva, no reconstrucción", nombre: "Jorge Reyes", credito: "Foto: Tilemy Santiago Gómez, CC BY-SA 4.0" }),
  plano("taller", { epoca: "Agrupación mexicana, desde los años setenta", nota: `Taller imaginado · ${REC.toLowerCase()}` }, 0.4),
  { ini: vi + 0.2, fin: d("s6", "objetos") - 0.1, epoca: "Del museo…", nombre: "Objetos en vitrina", nota: "Montaje conceptual" },
  { ini: d("s6", "nuevas") + 0.1, fin: P("vitrinaEscena").fin - 0.05, epoca: "…al escenario", nombre: "Otra función, otro público", nota: "Montaje conceptual" },
  plano("escenaMetal", { epoca: "México, desde los años noventa", nombre: "Metal de inspiración prehispánica", nota: REC }, 0.3),
  { ini: ce + 0.2, fin: d("s7", "mitología") - 0.2, epoca: "Guadalajara, Jalisco", nombre: "Cemican", lugar: "Wacken Open Air, 2018", credito: WAC },
  { ini: d("s7", "mitología") - 0.05, fin: d("s7", "iconografía") + 0.02, epoca: "Mitología", nombre: "Quetzalcóatl o Xólotl", credito: "Escaneo 3D de una copia: Världskulturmuseerna, CC BY" },
  { ini: d("s7", "iconografía") + 0.15, fin: d("s7", "instrumentación") + 0.02, epoca: "Iconografía", nombre: "Tocado y máscara", credito: WAC },
  { ini: d("s7", "instrumentación") + 0.2, fin: P("cemican").fin, epoca: "Instrumentación", nombre: "Aerófono en el micrófono", lugar: "Cemican, Wacken Open Air, 2018", credito: WAC },
  plano("libro", { epoca: "Arqueólogo, INAH", nombre: "Stephen Castillo Bernal", nota: "Representación tipográfica, no es la cubierta" }, 0.3),
  plano("plazaOndas", { epoca: "Arqueoacústica", nombre: "Una plaza y su sonido", nota: "Simulación conceptual · esquema de ondas" }, 0.35),
  plano("mapaSitios", { epoca: "Tres sitios estudiados", nombre: "Paisajes sonoros" }),
  plano("castillo", { epoca: "Chichén Itzá, Yucatán", nombre: "El Castillo", lugar: "Que su eco fuera buscado es una hipótesis", credito: "Modelo 3D: Mirfen, CC BY" }),
  plano("palenque", { epoca: "Palenque, Chiapas", nombre: "Patio de El Palacio", credito: "Escaneo 3D: dbolanos414, CC BY · ondas ilustrativas" }),
  plano("monteAlban", { epoca: "Monte Albán, Oaxaca", nombre: "La Gran Plaza", nota: "Reconstrucción hipotética y simplificada" }),
  { ini: esc("s9").ini + 0.25, fin: d("s9", "cine") - 0.1, epoca: "Pintura", nombre: "El flechador", lugar: "Saturnino Herrán, 1917" },
  { ini: d("s9", "cine"), fin: d("s9", "literatura") + 0.1, epoca: "Cine", nombre: "Otras miradas" },
  { ini: d("s9", "literatura") + 0.2, fin: P("artes").fin, epoca: "Literatura", nombre: "Otras palabras" },
  plano("museo", { epoca: "Galería virtual", nombre: "Piezas arqueológicas", lugar: "La escultura de la derecha es una copia", credito: "Fotos: The Met, CC0 · Escaneos: Världskulturmuseerna, CC BY" }),
];
