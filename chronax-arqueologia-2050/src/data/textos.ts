/** Rótulos por toma. `r` es la referencia o el crédito. `a` y `b` recortan el tiempo dentro de la toma, en segundos. */
export type Rotulo = { t?: string; s?: string; r?: string; a?: number; b?: number; arriba?: boolean };
export const ROTULOS: Record<string, Rotulo[]> = {
  sol1906: [{ t: "Pirámide del Sol, 1906", s: "Teotihuacan", r: "Foto: Berry, Kelley & Chadwick, Library of Congress", a: 0.1 }],
  excava: [{ t: "Excavación, 1932", s: "Xolalpan, Teotihuacan", r: "Foto: Sigvald Linné, CC0" }],
  red1: [{ r: "Rutas esquemáticas entre sitios abiertos al público", a: 1.2 }],
  aguada: [{ t: "Aguada Fénix", s: "Tabasco, 1000 a 800 a. C.", r: "Foto: Takeshi Inomata, CC BY 4.0", a: 0.15, b: 1.75 }, { t: "Aguada Fénix", s: "Tabasco, 1000 a 800 a. C.", r: "Inomata et al., Nature, 2020, y Science Advances, 2025", a: 1.75, arriba: true }],
  ocomtun: [{ t: "Ocomtún", s: "Campeche. Esquema a partir del boletín", r: "INAH, boletín 384, 2023" }],
  valeriana: [{ t: "Valeriana", s: "Campeche. Imagen LiDAR publicada", r: "Auld-Thomas et al., Antiquity, 2024" }],
  detecta: [{ t: "Detección automática", s: "Simulación con puntajes ilustrativos", r: "Character et al., J. of Archaeological Science, 2024", a: 0.5 }],
  bases: [{ s: "Datos simulados", a: 0.4 }],
  adn: [{ t: "ADN antiguo en Chichén Itzá", s: "64 individuos, todos varones; hay parientes cercanos y dos pares de gemelos idénticos", r: "Barquera et al., Nature, 2024", a: 1.4 }],
  chichen: [{ t: "Chichén Itzá", s: "Yucatán", r: "Foto: Dronepicr, CC BY 3.0", arriba: true }],
  obsidiana: [{ t: "Fluorescencia de rayos X", s: "Señala el yacimiento de origen. Espectro ilustrativo", a: 0.2 }],
  intercambio: [{ t: "Obsidiana de Otumba", s: "Periodo Arcaico, Cuenca de México", r: "Acosta y García, Latin American Antiquity, 2022", a: 0.2, arriba: true }],
  quemada: [{ t: "La Quemada", s: "Zacatecas", r: "Foto: Bernardo Bolaños, CC BY-SA 3.0", a: 0.3 }],
  areas: [{ s: "Límites aproximados", r: "Según Kirchhoff, 1943 y 1954", a: 4.8, b: 8.3 }],
  centro: [{ t: "Teotihuacan", s: "Estado de México", r: "Foto: Burkhard Mücke, CC BY-SA 4.0" }],
  occidente: [{ t: "Guachimontones", s: "Jalisco", r: "Foto: Mfuentes, CC BY-SA 3.0" }],
  norte: [{ t: "Paquimé", s: "Chihuahua", r: "Foto: Levi bernardo, CC BY-SA 3.0" }],
  redes: [{ r: "Rutas ilustrativas", a: 0.3 }],
  digital: [{ t: "De la fotografía al modelo", s: "Teotihuacan", r: "Foto: Burkhard Mücke, CC BY-SA 4.0", a: 0.3 }],
  teo_aereo: [{ t: "Teotihuacan, siglos IV a VI", s: "Modelo propio. El INAH y la UNAM publican los suyos en línea", r: "FES Aragón, UNAM, e INAH", a: 0.5 }],
  tingambato: [{ t: "Tingambato", s: "Michoacán. Museo de sitio renovado en 2024", r: "INAH, boletín 723. Foto: Papo y nuno, CC BY-SA 3.0", a: 0.15 }],
  teo_ra: [{ t: "Reconstrucción hipotética", s: "Modelo propio sobre la fotografía actual", r: "Foto: Burkhard Mücke, CC BY-SA 4.0", a: 1.3 }],
  galeria: [{ t: "Colecciones digitales", s: "Escaneos de piezas y réplicas", r: "Modelos 3D CC BY 4.0 y CC0" }],
  barro: [{ t: "Tequio", s: "Trabajo comunitario en San Juan Achiutla, Oaxaca, 2021", r: "Foto: Eduardo Ruiz Mondragón, CC BY-SA 4.0", a: 0.3 }],
  ekbalam: [{ t: "Ek Balam", s: "Yucatán. Conservación con la comunidad", r: "Alonso Olvera, 2018. Foto: S. Hahn Darlin, CC BY 2.0", a: 0.3 }],
  ekbalam2: [{ t: "Ek Balam", s: "Acrópolis", r: "Foto: Bernard Dupont, CC BY-SA 2.0", a: 0.2 }],
  erosion: [{ s: "Simulación de desgaste en piedra", a: 0.5 }],
  ciudad: [{ t: "Iztaccíhuatl, 1985", s: "Trabajo arqueológico junto al glaciar", r: "Foto: Albaraca 1, CC BY-SA 4.0", b: 1.05 }, { t: "Ciudad de México", r: "Foto: NASA, desde la Estación Espacial", a: 1.15 }],
  saqueo: [{ t: "Vigilancia del saqueo", s: "Simulación: relieve perdido entre dos vuelos", a: 0.4 }],
  sierra1: [{ t: "Cueva El Ratón", s: "Sierra de San Francisco, Baja California Sur", r: "Foto: Alejandro D. Camargo González, CC BY-SA 3.0", a: 0.3 }],
  sierra2: [{ t: "Patrimonio Mundial desde 1993", s: "Proyecto de conservación en curso", r: "INAH, CNCPC. Foto: Alejandro D. Camargo González", a: 0.2 }],
  panel: [{ s: "Realce digital sobre una fotografía real", a: 0.9 }],
  atardecer: [{ s: "Reconstrucción hipotética sobre un paisaje generado", a: 2.0 }],
  antes: [{ t: "Teotihuacan, 1932", s: "Lavado de tiestos", r: "Foto: Sigvald Linné, CC0", b: 1.4 }, { t: "Ciudad de México, 1978", s: "Hallazgo de la Coyolxauhqui", r: "Museo Archivo de la Fotografía, CC0", a: 1.5 }],
  aerea: [{ t: "Guachimontones", s: "Jalisco. Círculo 2", r: "Foto: Tlatollotl, CC BY-SA 4.0", a: 0.3 }],
};
/** Tomas con imagen generada: llevan aviso propio. */
export const GENERADAS = new Set(["arqueologa", "tiestos", "campo", "laboratorio", "equipo", "estudiantes", "comunidad", "topografa", "taller", "restauradora", "atardecer", "ahora"]);
/** Frases pedidas en el guion. Los tiempos son relativos a la toma indicada. */
export const FRASES: { toma: string; a: number; hasta: string; b: number; lineas: string[]; nota?: string; y?: number; talla?: number }[] = [
  { toma: "avion", a: 0.35, hasta: "avion", b: 4.95, lineas: ["LiDAR:", "redescubriendo", "paisajes antiguos"] },
  { toma: "campo", a: 0.6, hasta: "campo", b: 7.0, lineas: ["La inteligencia artificial", "como herramienta,", "no como sustituto"] },
  { toma: "areas", a: 9.4, hasta: "areas", b: 15.9, lineas: ["Del territorio", "a las redes", "de interacción"], nota: "Propuesta teórica en debate. Las tres áreas siguen en uso." },
  { toma: "tingambato", a: 0.35, hasta: "tingambato", b: 3.7, lineas: ["Nuevas formas", "de experimentar", "el pasado"] },
  { toma: "restauradora", a: 0.2, hasta: "panel", b: 3.05, lineas: ["Investigar,", "conservar y proteger"] },
];
export const AVISO_LIDAR = { toma: "paisaje", a: 0.9, b: 6.3, t: "El LiDAR señala posibles vestigios.", s: "La verificación en campo los confirma." };
