import { loadFont } from "@remotion/fonts"; import { staticFile } from "remotion";
export const FPS = 30, AN = 1080, AL = 1920;
export const C = { noche: "#07090a", hueso: "#f3ebdd", jade: "#2fa57f", jadeClaro: "#7fe0bc", azul: "#3e9bd6", azulClaro: "#a8ddf7", oro: "#d9b36a", oroClaro: "#f4dda6", tierra: "#8a6a4a", piedra: "#b7a78f", rojo: "#e2603c" };
export const F = { sans: "Archivo", mono: "IBM Plex Mono", marca: "Cormorant Garamond" };
const f = (family: string, url: string, weight: string, extra: object = {}) => loadFont({ family, url: staticFile(`fonts/${url}`), weight, ...extra });
f("Archivo", "archivo-latin-standard-normal.woff2", "100 900", { stretch: "62% 125%" }); f("IBM Plex Mono", "ibm-plex-mono-latin-400-normal.woff2", "400"); f("IBM Plex Mono", "ibm-plex-mono-latin-500-normal.woff2", "500");
f("Cormorant Garamond", "cormorant-garamond-latin-600-normal.woff2", "600"); f("Cormorant Garamond", "cormorant-garamond-latin-600-italic.woff2", "600", { style: "italic" });
f("Inter Griego", "inter-greek-700-normal.woff2", "700");
export const SOMBRA = "0 2px 5px rgba(0,0,0,.85), 0 0 26px rgba(0,0,0,.6)";
