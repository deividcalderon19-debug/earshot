// Identificación de lo que se ve: qué es, de dónde viene, quién lo registró y si es archivo o recreación.
import { PLANOS } from "../mundo/planos";

export type Etiqueta = { ini: number; fin: number; epoca?: string; nombre?: string; lugar?: string; credito?: string; nota?: string };
const P = (id: string) => { const p = PLANOS.find((x) => x.id === id); if (!p) throw new Error(`Plano desconocido: ${id}`); return p; };
const plano = (id: string, e: Omit<Etiqueta, "ini" | "fin">, a = 0.14, b = -0.04): Etiqueta => ({ ini: P(id).ini + a, fin: P(id).fin + b, ...e });
const FOTO98 = "3D con la fotografía de la prenda original", ESQ = "Recreación esquemática";

export const ETIQUETAS: Etiqueta[] = [
  plano("historicas", { epoca: "Archivo", nombre: "La Selección en el tiempo", credito: "Dominio público, Wikimedia Commons" }),
  plano("celebran", { epoca: "11 de junio de 2026", nombre: "Afición en la Ciudad de México", credito: "Fotografías: Wotancito · O. D. Sandoval Sida, CC BY 4.0" }),
  plano("solCamiseta", { epoca: "Posclásico tardío y 1998", nombre: "De la piedra a la tela", credito: "Escaneo 3D de la Piedra del Sol · Camiseta: foto de ProtoplasmaKid" }, 0.2),
  plano("figurillas", { epoca: "Más de 3 000 años de historia", nombre: "Jugadores de pelota", credito: "Met · LACMA · colecciones de museo, dominio público" }),
  plano("canchas", { epoca: "Patrimonio arqueológico", nombre: "Canchas de juego de pelota", credito: "Anagoria · A. Linares García · A. McMillan" }),
  plano("reconstruccion", { epoca: "Cancha con planta en forma de I", nombre: "Una tradición distinta del fútbol", nota: "Reconstrucción genérica, no es un sitio concreto" }),
  plano("relieve", { epoca: "El Tajín, Veracruz", nombre: "Tablero del Juego de Pelota Sur", credito: "Fotografía: Simon Burchell, CC BY-SA 3.0" }),
  plano("ulama", { epoca: "Tradición viva", nombre: "Ulama de cadera, Sinaloa", credito: "Fotografías: M. Bueker, 2004, CC BY-SA 3.0" }),
  plano("foto98", { epoca: "Francia 1998", nombre: "El uniforme de ABA Sport", lugar: "Exposición en el Museo Franz Mayer", credito: "Fotografía: ProtoplasmaKid, 2026, CC BY 4.0" }),
  plano("jersey98", { epoca: "Francia 1998", nombre: "Uniforme de la Selección", nota: FOTO98 }),
  plano("comparacion", { epoca: "Museo Nacional de Antropología", nombre: "Camiseta y Piedra del Sol", credito: "Fotografía de la piedra: Anagoria, CC BY 3.0" }),
  plano("qatar", { epoca: "Qatar 2022", nombre: "Camiseta de la Selección", credito: "Fotografías: H. Zohrevand · ProtoplasmaKid, CC BY 4.0" }),
  plano("quetzalcoatl", { epoca: "Tula, Hidalgo", nombre: "Relieve asociado a Quetzalcóatl", credito: "Escaneo 3D: jorgecu, CC BY 4.0" }),
  plano("calle26", { epoca: "30 de junio de 2026", nombre: "La camiseta, en la calle", lugar: "Celebración tras el México-Ecuador", credito: "Fotografía: Wotancito, CC BY 4.0" }),
  plano("sol26", { epoca: "Mundial de 2026", nombre: "Dorso de la camiseta y Piedra del Sol", nota: "3D a partir de una fotografía" }),
  plano("mosaico", { epoca: "Liga mexicana", nombre: "Cuatro clubes, cuatro referencias" }, 0.2),
  plano("xolos", { epoca: "Club Tijuana", nombre: "Xolos", lugar: "Estadio Caliente · Joe Corona, 2012", credito: "Chiko elektriko · Hefebreo · Canarian, CC BY y CC BY-SA" }),
  plano("inframundo", { epoca: "Perros e inframundo", nombre: "Xólotl y Mictlantecuhtli", credito: "Escaneos: artsmia, Världskulturmuseerna y sdcelar" }),
  plano("pumas", { epoca: "Pumas de la UNAM, 2016", nombre: "Mural de Juan O'Gorman", credito: "Fotografías: Luis Alvaz, CC BY-SA 4.0", nota: `${ESQ} de la camiseta` }),
  plano("america", { epoca: "Club América", nombre: "Guillermo Ochoa y los malacates", lugar: "Foto de 2013; el uniforme aludido es de 2008", credito: "G. Garitan, CC BY-SA 3.0 · Gary Todd, CC0" }),
  plano("alebrijes", { epoca: "Alebrijes de Oaxaca, 2019", nombre: "Grecas de Mitla", credito: "Fotografía: Leonardo Vazquez, CC BY-SA 4.0", nota: `${ESQ}, no es el uniforme oficial` }),
  plano("obra", { epoca: "Década de 1960", nombre: "Se levanta el Estadio Azteca", lugar: "Pedro Ramírez Vázquez y Rafael Mijares", nota: "Reconstrucción 3D simplificada" }, 0.2),
  plano("azteca86", { epoca: "Mundial de 1986", nombre: "Estadio Azteca", credito: "Karl Oppolzer, CC BY-SA 3.0 · Luicheto, CC BY-SA 4.0" }),
  plano("cuAire", { epoca: "Ciudad Universitaria", nombre: "Estadio Olímpico Universitario", credito: "Fotografías: ProtoplasmaKid, 2026, CC BY 4.0" }),
  plano("mural", { epoca: "Diego Rivera", nombre: "La universidad, la familia y el deporte en México", credito: "Fotografía: Luisalvaz, CC BY-SA 4.0" }),
  plano("serpiente", { epoca: "Detalle del mural", nombre: "Serpiente emplumada", credito: "Fotografía: Luisalvaz, CC BY-SA 4.0" }),
  plano("maiz", { epoca: "Detalle del mural", nombre: "Mazorcas de maíz", credito: "Fotografía: Luisalvaz, CC BY-SA 4.0" }),
  plano("pelotas", { epoca: "Museo Nacional de Antropología", nombre: "Pelota de hule y balones modernos", credito: "Fotografía: Gary Todd, CC0" }),
  plano("azteca", { epoca: "México 1986", nombre: "Balón Azteca, de Adidas", nota: "Textura tomada de un balón original" }),
  plano("greca", { epoca: "Detalle", nombre: "Las grecas del balón y Mitla", credito: "Thelmadatter, CC BY-SA 3.0" }),
  plano("loxus", { epoca: "Liga MX, 2019-2020", nombre: "Balón Loxus, de Voit", nota: `${ESQ} a partir de descripciones` }),
  plano("aros", { epoca: "Chichén Itzá, Yucatán", nombre: "Marcador del juego de pelota", credito: "Fotografías: HJPD · Kåre Thor Olsen, CC BY y CC BY-SA 3.0" }),
  plano("aficion", { epoca: "11 de junio de 2026", nombre: "Ángel de la Independencia", credito: "Fotografía: Wotancito, CC BY 4.0" }),
  plano("escudos", { epoca: "Escudos en prendas originales", nombre: "Un emblema que cambia", credito: "Fotografías: ProtoplasmaKid, 2026, CC BY 4.0" }),
  plano("comercio", { epoca: "Patrimonio y mercado", nombre: "Del objeto a la mercancía", nota: "Recreación digital" }),
  plano("predominio", { epoca: "Diversidad arqueológica", nombre: "No todo es mexica", credito: "Escaneos 3D: carrollths, bcdh, unhvrc, zlonka y portunes" }, 0.2),
  plano("diversidad", { epoca: "México prehispánico", nombre: "Regiones culturales", credito: "Levi bernardo · A. Zwegers · A. Linares García", nota: "Zonas aproximadas, sin fronteras" }),
  plano("tribuna", { epoca: "11 de junio de 2026", nombre: "Partido inaugural del Mundial", credito: "Fotografía: O. D. Sandoval Sida, CC BY 4.0" }),
  plano("panorama", { epoca: "Reconstrucción genérica", nombre: "Cancha mesoamericana" }),
];
