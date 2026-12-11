// Sistema visual centralizado: paleta de pigmentos, tipografías, zonas seguras y curvas de movimiento.
import { Easing } from "remotion";

export const COLOR = {
  hematita: "#8E2A1E",
  hematitaOscura: "#5B1A12",
  azulMaya: "#4C93AE",
  malaquita: "#2E7A58",
  ocre: "#D19A35",
  ocreClaro: "#E2B45A",
  cal: "#EFE6D6",
  crema: "#F5EEDF",
  carbon: "#14110E",
  terracota: "#B4562F",
  piedra: "#2A2520",
} as const;

export const FONT = {
  serif: "Cormorant Garamond",
  sans: "Inter",
} as const;

export const W = 1080;
export const H = 1920;
export const FPS = 30;

/** Zona segura común a Reels y TikTok: deja libres la cabecera, la columna de botones y el pie. */
export const SAFE = { top: 236, bottom: 1490, left: 92, right: 948 } as const;

export const EASE = {
  cam: Easing.bezier(0.45, 0, 0.55, 1),
  out: Easing.bezier(0.16, 1, 0.3, 1),
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  soft: Easing.bezier(0.33, 0, 0.2, 1),
} as const;

/** Mitad del cruce entre escenas (cuadros). La transición de pigmento dura el doble. */
export const HALF = 14;
export const TRANS = HALF * 2;
