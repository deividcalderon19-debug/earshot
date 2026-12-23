// Identificación de cada obra en pantalla: época, pieza, procedencia y crédito.
import { dice, esc } from "../lib/tiempo";
import { PLANOS } from "../mundo/planos";

export type Etiqueta = { ini: number; fin: number; epoca?: string; nombre: string; lugar?: string; credito?: string; recon?: boolean; nota?: string };
const P = (id: string) => { const p = PLANOS.find((x) => x.id === id); if (!p) throw new Error(`Plano desconocido: ${id}`); return p; };
const plano = (id: string, e: Omit<Etiqueta, "ini" | "fin">, a = 0.12, b = -0.02): Etiqueta => ({ ini: P(id).ini + a, fin: P(id).fin + b, ...e });
const PRE = "Preclásico", CLA = "Clásico", POS = "Posclásico";
const obj = P("objetos").ini, fig = P("figurillas").ini, gal = P("galeria").ini;

export const ETIQUETAS: Etiqueta[] = [
  { ini: 5.75, fin: 7.7, epoca: `${CLA} · Área maya`, nombre: "Estela 31 de Tikal", lugar: "Réplica, Museo Nacional de Antropología", credito: "Escaneo 3D: Asinoscovich, CC BY" },
  { ini: 7.85, fin: 10.1, epoca: `${CLA} · Teotihuacán`, nombre: "Máscara de incensario", lugar: "Världskulturmuseerna, Suecia", credito: "Escaneo 3D: Världskulturmuseerna, CC BY" },
  { ini: 10.25, fin: 12.6, epoca: `${POS} · Mexica`, nombre: "Coatlicue", lugar: "Museo Nacional de Antropología", credito: "Escaneo 3D: gerarth_ortiz, CC BY" },
  { ini: fig + 0.25, fin: 16.85, epoca: PRE, nombre: "Figurillas de barro", lugar: "Tlatilco · Cleveland Museum of Art", credito: "Fotografías: CMA, CC0" },
  { ini: 17.0, fin: P("figurillas").fin, epoca: PRE, nombre: "Figura sentada", lugar: "Las Bocas, Puebla", credito: "Escaneo 3D: Kislak Collection, CC BY" },
  plano("mapaOlmeca", { epoca: PRE, nombre: "Centros olmecas", lugar: "Costa del golfo de México" }),
  plano("cabeza", { epoca: PRE, nombre: "Cabeza colosal olmeca", lugar: "Museo de Antropología de Xalapa", credito: "Escaneo 3D: rmark, CC BY", nota: "Escaneo 3D · escena recreada" }, 0.7),
  plano("mapaClasico", { epoca: CLA, nombre: "Tradiciones regionales", lugar: "Sitios de referencia" }, 0.3),
  { ini: gal + 0.15, fin: gal + 1.85, epoca: CLA, nombre: "El Tajín y Palenque", lugar: "Veracruz · Chiapas", credito: "Fotos: S. Burchell, CC BY-SA 4.0 · D. G. Jarvis, CC BY-SA 2.0" },
  { ini: gal + 2.0, fin: P("galeria").fin, epoca: CLA, nombre: "Monte Albán y Tikal", lugar: "Oaxaca · Petén, Guatemala", credito: "Fotos: Dacuauhtli, CC BY-SA 4.0 · R. Ostertag, CC BY-SA 2.5" },
  plano("relieve", { epoca: `${CLA} · Área maya`, nombre: "Glifos de Yaxchilán", lugar: "Museo Nacional de Antropología", credito: "Foto: J. C. Fonseca Mata, CC BY-SA 4.0" }, 0.05),
  plano("mural", { epoca: `${CLA} · Teotihuacán`, nombre: "Mural de Tepantitla", credito: "Foto: Á. de la Paz Franco, CC0" }, 0),
  plano("perfiles", { nombre: "", recon: true }),
  plano("mapaVinculos", { epoca: CLA, nombre: "Relaciones a distancia", lugar: "Trazos esquemáticos, no rutas exactas" }),
  plano("mapaEpiclasico", { epoca: "Del Clásico al Posclásico", nombre: "Centros en contacto", lugar: "Altiplano central y Yucatán" }, 0.3),
  plano("cacaxtla", { epoca: "Cacaxtla, Tlaxcala", nombre: "Hombre-ave", lugar: "Pintura mural en el sitio", credito: "Foto: A. P. Cervantes Gallardo, CC BY-SA 4.0" }, 0.05),
  plano("xochicalco", { epoca: "Xochicalco, Morelos", nombre: "Serpiente emplumada", lugar: "Relieve en piedra", credito: "Foto: MarianaFF, CC BY-SA 3.0" }, 0.05),
  plano("chacmool", { epoca: "Chichén Itzá", nombre: "Chac mool", lugar: "Modelo basado en ejemplares del sitio", recon: true }),
  plano("atlantes", { epoca: "Tula, Hidalgo", nombre: "Atlantes", lugar: "Modelo basado en las columnas del sitio", recon: true }, 0.2),
  plano("codice", { epoca: `${POS} · Mixteca`, nombre: "Códice Nuttall", lugar: "Museo Británico", credito: "Foto: Szilas, CC BY-SA 4.0", nota: "Páginas originales, montaje 3D" }, 0.3),
  { ini: obj + 0.05, fin: dice("s6", "objetos") + 0.2, epoca: `${POS} · Cholula`, nombre: "Cerámica policroma", lugar: "Cleveland Museum of Art", credito: "Foto: Sailko, CC BY 3.0" },
  { ini: dice("s6", "objetos") + 0.35, fin: dice("s6", "difusión") + 0.1, epoca: POS, nombre: "Turquesa y oro", lugar: "Disco, MNA · Bezote, The Met", credito: "Fotos: W. Sauber, CC BY-SA 3.0 · Sailko, CC BY 3.0" },
  { ini: dice("s6", "difusión") + 0.3, fin: P("objetos").fin, epoca: "Tradición Mixteca-Puebla", nombre: "Vasija policroma", lugar: "Motivos de xicalcoliuhqui y plumas", recon: true },
  plano("mapaRedes", { epoca: POS, nombre: "Redes de intercambio", lugar: "Trazos esquemáticos, no rutas exactas" }),
  plano("tenochtitlan", { epoca: `${POS} · Mexica`, nombre: "Tenochtitlan y el Templo Mayor", recon: true }, 0.3),
  plano("coatlicue", { epoca: "Mexica", nombre: "Coatlicue", lugar: "Museo Nacional de Antropología", credito: "Escaneo 3D: gerarth_ortiz, CC BY" }),
  plano("piedraSol", { epoca: "Mexica", nombre: "Piedra del Sol", lugar: "Museo Nacional de Antropología", credito: "Foto: Anagoria, CC BY 3.0" }),
  plano("piedraTizoc", { epoca: "Mexica", nombre: "Piedra de Tízoc", lugar: "Museo Nacional de Antropología", credito: "Foto: G. L. Todd, CC0" }),
  { ini: P("galeriaFinal").ini + 0.6, fin: P("galeriaFinal").fin - 0.1, nombre: "", nota: "Galería virtual · interpretación visual" },
];

const d = (p: string, n = 1) => dice("s4", p, n), i4 = esc("s4").ini + 0.3, f4 = esc("s4").fin;
/** Escena 4: etiquetas de cada mitad de la pantalla. */
export const TEO: Etiqueta[] = [
  { ini: i4, fin: d("arte", 2) - 0.15, epoca: "Teotihuacán", nombre: "Calzada de los Muertos", recon: true },
  { ini: d("arte", 2) + 0.05, fin: d("deidades") - 0.25, epoca: "Teotihuacán", nombre: "Máscaras de incensario", credito: "Escaneos 3D: Världskulturmuseerna, CC BY y CC0" },
  { ini: d("deidades") - 0.15, fin: d("figuras") - 0.08, epoca: "Teotihuacán", nombre: "Templo de la Serpiente Emplumada", credito: "Foto: Peachseltzer, CC BY-SA 4.0" },
  { ini: d("figuras"), fin: d("Pasztory") - 0.15, epoca: "Teotihuacán", nombre: "Mural de Tepantitla", credito: "Foto: HJPD, CC BY-SA 3.0" },
  { ini: d("Pasztory"), fin: f4, epoca: "Teotihuacán", nombre: "Calzada de los Muertos", recon: true },
];
export const MAYA: Etiqueta[] = [
  { ini: i4, fin: d("gobernantes") - 0.55, epoca: "Área maya", nombre: "Estela 31 de Tikal", credito: "Escaneo 3D de réplica: Asinoscovich, CC BY" },
  { ini: d("gobernantes") - 0.45, fin: d("acontecimientos") - 0.1, epoca: "Área maya", nombre: "Estela 11 de Yaxchilán", credito: "Escaneo 3D: rmark, CC BY" },
  { ini: d("acontecimientos"), fin: d("dinastías") - 0.25, epoca: "Área maya", nombre: "Escritura jeroglífica", credito: "Foto: J. C. Fonseca Mata, CC BY-SA 4.0" },
  { ini: d("dinastías") - 0.15, fin: d("arte", 2) + 1.3, epoca: "Palenque", nombre: "Noble maya · K’inich Janaab’ Pakal", credito: "Foto: W. Sauber, CC BY-SA 3.0 · Vaciado 3D: A. Tokovinine, CC BY" },
  { ini: d("Pasztory"), fin: f4, epoca: "Área maya", nombre: "Estela 31 de Tikal", credito: "Escaneo 3D de réplica: Asinoscovich, CC BY" },
];
