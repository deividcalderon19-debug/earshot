// Atajos compartidos por las escenas: luces de estudio, textos en lienzo y tarjetas de pantalla.
import * as THREE from "three";
import { fuentes } from "../fuentes";
import { F } from "../theme";
import { textura } from "./recursos";
import { lienzo } from "./utileria";

const parte = (x: CanvasRenderingContext2D, s: string, w: number) => { const o: string[] = []; let l = ""; for (const p of s.split(" ")) { const q = l ? `${l} ${p}` : p; if (x.measureText(q).width > w && l) { o.push(l); l = p; } else l = q; } if (l) o.push(l); return o; };
export type OpTarjeta = { w?: number; h?: number; foto?: string; enc?: [number, number, number]; titulo: string; sub?: string; canal?: string; anio?: string; tono?: string; estilo?: "cultural" | "noventa" | "publicacion"; oscurece?: number };
/** Tarjeta tipográfica propia para una pantalla. No reproduce fotogramas ni logotipos de los programas. */
export const tarjeta = async (o: OpTarjeta): Promise<THREE.Texture> => {
  await fuentes; const W = o.w ?? 1200, H = o.h ?? 900, im = o.foto ? ((await textura(`img/${o.foto}.jpg`)).image as HTMLImageElement) : null;
  return lienzo(W, H, (x) => {
    x.fillStyle = "#101518"; x.fillRect(0, 0, W, H);
    const pinta = (y0: number, alto: number) => { if (!im) return; const [u, v, z] = o.enc ?? [0.5, 0.5, 1], e = Math.max(W / im.width, alto / im.height) * z, iw = W / e, ih = alto / e, sx = Math.min(Math.max(0, u * im.width - iw / 2), im.width - iw), sy = Math.min(Math.max(0, (1 - v) * im.height - ih / 2), im.height - ih); x.drawImage(im, sx, sy, iw, ih, 0, y0, W, alto); };
    if (o.estilo === "noventa") {
      const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, "#5a1531"); g.addColorStop(0.5, "#a3462a"); g.addColorStop(1, "#1d2f4d"); x.fillStyle = g; x.fillRect(0, 0, W, H); for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(255,220,150,${0.02 + 0.03 * (i % 3)})`; x.beginPath(); x.moveTo(W * 0.5, H * 1.2); const a = -Math.PI + (i / 25) * Math.PI; x.lineTo(W * 0.5 + Math.cos(a) * W * 1.4, H * 1.2 + Math.sin(a) * W * 1.4); x.lineTo(W * 0.5 + Math.cos(a + 0.05) * W * 1.4, H * 1.2 + Math.sin(a + 0.05) * W * 1.4); x.fill(); }
      const v = x.createRadialGradient(W / 2, H / 2, H * 0.2, W / 2, H / 2, W * 0.7); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,.55)"); x.fillStyle = v; x.fillRect(0, 0, W, H); x.textAlign = "center"; let p = 190; x.font = `italic 600 ${p}px ${F.serif}`; const ls = o.titulo.split("/").map((s) => s.trim()); while (Math.max(...ls.map((l) => x.measureText(l).width)) > W * 0.84) x.font = `italic 600 ${--p}px ${F.serif}`; ls.forEach((l, i) => { const y = H * 0.52 + (i - (ls.length - 1) / 2) * p * 0.98 + p * 0.3; for (let k = 9; k > 0; k--) { x.fillStyle = "rgba(20,6,10,.5)"; x.fillText(l, W / 2 + k, y + k); } const q = x.createLinearGradient(0, y - p * 0.7, 0, y + p * 0.1); q.addColorStop(0, "#fff3cf"); q.addColorStop(0.5, "#f0c25a"); q.addColorStop(1, "#b8782a"); x.fillStyle = q; x.fillText(l, W / 2, y); }); if (o.sub) { x.fillStyle = "#f6e6c4"; x.font = `600 46px ${F.sans}`; x.fillText(o.sub, W / 2, H * 0.86); } return;
    }
    if (o.estilo === "publicacion") { x.fillStyle = "#f3ead7"; x.fillRect(0, 0, W, H); pinta(0, H * 0.66); x.fillStyle = "#1b1712"; let p = Math.round(W * 0.078); x.font = `600 ${p}px ${F.serif}`; let ls = parte(x, o.titulo, W * 0.88); while (ls.length > 2) { x.font = `600 ${--p}px ${F.serif}`; ls = parte(x, o.titulo, W * 0.88); } ls.forEach((l, i) => x.fillText(l, W * 0.06, H * 0.66 + p * (1.15 + i * 1.0))); x.fillStyle = "#8a5a2c"; x.font = `600 ${Math.round(W * 0.036)}px ${F.sans}`; if (o.sub) x.fillText(o.sub, W * 0.06, H * 0.945); return; }
    pinta(0, H); const g = x.createLinearGradient(0, H * 0.15, 0, H); g.addColorStop(0, "rgba(8,11,12,0)"); g.addColorStop(0.55, `rgba(8,11,12,${o.oscurece ?? 0.62})`); g.addColorStop(1, "rgba(8,11,12,.92)"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.fillStyle = o.tono ?? "#e3bd6a"; x.fillRect(64, H - 96, 120, 7);
    let p = Math.round(W * 0.105); x.font = `600 ${p}px ${F.serif}`; let ls = parte(x, o.titulo, W - 128); while (ls.length > 2) { x.font = `600 ${--p}px ${F.serif}`; ls = parte(x, o.titulo, W - 128); } const y0 = H - 210 - (ls.length - 1) * p * 0.94; x.fillStyle = "#f3ead7"; ls.forEach((l, i) => x.fillText(l, 60, y0 + i * p * 0.94)); x.font = `600 50px ${F.sans}`; x.fillStyle = o.tono ?? "#e3bd6a"; x.fillText([o.canal, o.anio].filter(Boolean).join("  ·  "), 64, H - 132); if (o.sub) { x.font = `500 36px ${F.sans}`; x.fillStyle = "rgba(243,234,215,.92)"; x.fillText(o.sub, 210, H - 82); }
  });
};
