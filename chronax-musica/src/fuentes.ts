import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

const inter = [400, 500, 600, 700].map((w) => loadFont({ family: "Inter", url: staticFile(`fonts/inter-latin-${w}-normal.woff2`), weight: String(w) }));
const cormorant = ([["500", "normal"], ["600", "normal"], ["500", "italic"], ["600", "italic"]] as const).map(([w, s]) => loadFont({ family: "Cormorant Garamond", url: staticFile(`fonts/cormorant-garamond-latin-${w}-${s}.woff2`), weight: w, style: s }));
/** Se resuelve cuando todas las fuentes están listas; el lienzo de rótulos las necesita antes de dibujar. */
export const fuentes = Promise.all([...inter, ...cormorant]);
