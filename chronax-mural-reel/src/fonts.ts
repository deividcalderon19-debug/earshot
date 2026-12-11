import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
import { FONT } from "./theme";

const faces: Array<[string, string, string, "normal" | "italic"]> = [
  [FONT.serif, "cormorant-garamond-latin-500-normal.woff2", "500", "normal"],
  [FONT.serif, "cormorant-garamond-latin-600-normal.woff2", "600", "normal"],
  [FONT.serif, "cormorant-garamond-latin-700-normal.woff2", "700", "normal"],
  [FONT.serif, "cormorant-garamond-latin-500-italic.woff2", "500", "italic"],
  [FONT.serif, "cormorant-garamond-latin-600-italic.woff2", "600", "italic"],
  [FONT.sans, "inter-latin-400-normal.woff2", "400", "normal"],
  [FONT.sans, "inter-latin-500-normal.woff2", "500", "normal"],
  [FONT.sans, "inter-latin-600-normal.woff2", "600", "normal"],
  [FONT.sans, "inter-latin-700-normal.woff2", "700", "normal"],
];

export const fontsReady = Promise.all(
  faces.map(([family, file, weight, style]) =>
    loadFont({ family, url: staticFile(`fonts/${file}`), weight, style }),
  ),
);
