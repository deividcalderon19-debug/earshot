// Letras en el espacio, con las fuentes de la marca.
import * as THREE from "three";
import { fuentes } from "../fuentes";
import { F } from "../theme";

export type OpLetrero = { alto: number; color?: string; peso?: number; fuente?: "serif" | "sans"; brillo?: number; op?: number; espacio?: number; aditivo?: boolean; borde?: string };
/** Una o varias líneas de texto en un plano. `alto` es la altura de cada línea en unidades del mundo. */
export const letrero = async (txt: string | string[], o: OpLetrero) => {
  await fuentes; const ls = Array.isArray(txt) ? txt : [txt], px = 220, f = `${o.peso ?? 600} ${px}px ${F[o.fuente ?? "serif"]}`; const c = document.createElement("canvas"), x = c.getContext("2d") as CanvasRenderingContext2D; x.font = f; const an = (s: string) => x.measureText(s).width + (o.espacio ?? 0) * px * s.length;
  const W = Math.ceil(Math.max(...ls.map(an)) + 60), H = Math.ceil(px * 1.12 * ls.length + 50); c.width = W; c.height = H; x.font = f; x.textBaseline = "alphabetic"; x.fillStyle = o.color ?? "#efe5d0"; if (o.espacio) (x as unknown as { letterSpacing: string }).letterSpacing = `${o.espacio * px}px`;
  ls.forEach((s, i) => { const X = (W - an(s)) / 2, Y = px * (0.92 + i * 1.12); if (o.borde) { x.strokeStyle = o.borde; x.lineWidth = 7; x.strokeText(s, X, Y); } else x.fillText(s, X, Y); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const h = (o.alto * H) / (px * 1.12), w = (h * W) / H;
  const m = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, side: THREE.DoubleSide, opacity: o.op ?? 1, blending: o.aditivo ? THREE.AdditiveBlending : THREE.NormalBlending }); m.color.setScalar(o.brillo ?? 1); const g = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); g.renderOrder = 3; g.userData.w = w; return g;
};
