// Detalles señalados en cada imagen (coordenadas normalizadas de la imagen, radio en píxeles de la imagen),
// encuadres preferidos y correcciones de exposición. Los rótulos describen lo que se ve o lo que la fuente
// documenta; no proponen lecturas iconográficas nuevas.
export type DetailSpot = { id: string; u: number; v: number; r: number; label: string; labelBelow?: boolean; at?: number };

export const DETAILS: Record<string, DetailSpot[]> = {
  "met-teotihuacan-mural-2012-517-1": [
    { id: "ojo", u: 0.39, v: 0.445, r: 120, label: "Rostro frontal", labelBelow: true },
    { id: "banda", u: 0.5, v: 0.185, r: 150, label: "Banda de triángulos" },
  ],
  "vestidosdesacerdotes-hombre-ave": [
    { id: "serpiente", u: 0.31, v: 0.68, r: 120, label: "Serpiente emplumada", labelBelow: true },
    { id: "ave", u: 0.52, v: 0.14, r: 110, label: "Atuendo de ave", labelBelow: true },
  ],
  "mural-hombre-jaguar-cacaxtla": [{ id: "jaguar", u: 0.47, v: 0.3, r: 190, label: "Piel de jaguar", labelBelow: true }],
  "atetelco-jaguars-1": [{ id: "felino", u: 0.33, v: 0.57, r: 150, label: "Felino" }],
  "teotihuacan-tepantitla-tlalocan": [{ id: "figuras", u: 0.665, v: 0.5, r: 100, label: "Figuras humanas" }],
  "room-1-replica-of-bonampak-murals-maya-national-museum-of-antropology-": [
    { id: "elite", u: 0.38, v: 0.29, r: 230, label: "Personajes de la élite", labelBelow: true },
    { id: "musicos", u: 0.38, v: 0.665, r: 230, label: "Músicos y danzantes" },
  ],
  "monte-alban-wandmalereien-grab-105-1": [{ id: "procesion", u: 0.55, v: 0.64, r: 210, label: "Personaje de la procesión" }],
  "templo-de-las-pinturas-tulum-quintana-roo-mexico-20130905-03": [{ id: "manos", u: 0.49, v: 0.61, r: 260, label: "Manos pintadas en rojo" }],
};

/** Encuadres preferidos por imagen: [focoX, focoY, zoom] al inicio y al final del plano. */
export const CAMS: Record<string, [number, number, number][]> = {
  "met-teotihuacan-mural-2012-517-1": [[0.5, 0.45, 1.0], [0.5, 0.42, 1.1]],
  "teotihuacan-temple-of-quetzalcoatl-in-original-colors-replica": [[0.62, 0.6, 1.3], [0.52, 0.55, 1.08]],
  "el-tajn-pirmide-de-los-nichos": [[0.5, 0.42, 1.0], [0.5, 0.38, 1.1]],
  "mural-de-la-batalla-en-cacaxtla-tlaxcala": [[0.4, 0.5, 1.7], [0.84, 0.5, 1.7]],
  "vestidosdesacerdotes-hombre-ave": [[0.5, 0.45, 1.0], [0.48, 0.5, 1.06]],
  "mural-hombre-jaguar-cacaxtla": [[0.5, 0.35, 1.0], [0.5, 0.45, 1.08]],
  "tetitla-jaguars-1": [[0.4, 0.6, 1.9], [0.55, 0.6, 2.0]],
  "atetelco-jaguars-1": [[0.4, 0.52, 1.3], [0.45, 0.52, 1.4]],
  "teotihuacan-tepantitla-tlalocan": [[0.45, 0.45, 1.15], [0.6, 0.45, 1.3]],
  "interior-replica-of-tomb-104-of-mount-albn-200-500-ce-oaxaca-national-": [[0.45, 0.4, 1.35], [0.45, 0.38, 1.02]],
  "replica-of-tomb-104-of-mount-albn-200-500-ce-oaxaca-national-museum-of": [[0.55, 0.45, 1.0], [0.47, 0.72, 2.3]],
  "monte-alban-wandmalereien-grab-105-1": [[0.4, 0.55, 1.15], [0.7, 0.55, 1.25]],
  "fretsbldgatchico": [[0.35, 0.18, 1.7], [0.6, 0.18, 1.75]],
  "muralfragmentsbldg10tajin": [[0.45, 0.45, 1.5], [0.62, 0.45, 1.6]],
  "room-1-replica-of-bonampak-murals-maya-national-museum-of-antropology-": [[0.45, 0.22, 1.15], [0.4, 0.45, 1.15]],
  "murales-bonampak-idrg2": [[0.3, 0.45, 1.1], [0.55, 0.45, 1.15]],
  "bonampak-murals-july-2009-01": [[0.5, 0.45, 1.0], [0.55, 0.5, 1.1]],
  "el-castillo-tulum-ruinas-2023": [[0.45, 0.66, 1.5], [0.48, 0.64, 1.38]],
  "tulum-tancah-25": [[0.4, 0.55, 1.0], [0.45, 0.55, 1.1]],
  "templo-de-las-pinturas-tulum-quintana-roo-mexico-20130905-03": [[0.45, 0.55, 1.2], [0.49, 0.6, 1.5]],
  "xelha02": [[0.5, 0.45, 1.0], [0.55, 0.4, 1.12]],
  "tulum-templo-de-las-pinturas-1": [[0.75, 0.45, 1.5], [0.72, 0.45, 1.6]],
};

/** Corrección de exposición para fotografías muy oscuras (solo luz y contraste, sin tocar la forma). */
export const LOOKS: Record<string, string> = {
  "tetitla-jaguars-1": "brightness(1.5) contrast(1.08) saturate(1.15)",
  "interior-replica-of-tomb-104-of-mount-albn-200-500-ce-oaxaca-national-": "brightness(1.08)",
};
