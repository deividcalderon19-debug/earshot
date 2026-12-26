import type { Vista } from "../mundo/motor";
import { lim } from "../lib/tiempo";
import { C, F, H, SEGURA, W } from "../theme";

const G = 26;                                   // separación horizontal entre el punto y su rótulo
/** Dibuja los rótulos de las vistas activas en la posición proyectada de cada punto. */
export const rotula = (c: CanvasRenderingContext2D, vistas: { v: Vista; peso: number }[]) => {
  vistas.forEach(({ v, peso }) => {
    v.camera.updateMatrixWorld(); for (const r of v.rotulos) {
      const a = r.alfa * peso; if (a < 0.02) continue; const p = r.pos.clone().project(v.camera); if (p.z > 1) continue;
      const X = ((p.x + 1) / 2) * W, Y = ((1 - p.y) / 2) * H, s = r.tam ?? 1, lado = r.lado ?? "der"; let y = Y + (r.dy ?? 0); c.save(); c.globalAlpha = lim(a) * lim((y - 385) / 50);      // los que pasan detrás de la ficha superior se desvanecen
      c.font = `600 ${Math.round(33 * s)}px ${F.sans}`; const w1 = c.measureText(r.txt).width; c.font = `500 ${Math.round(24 * s)}px ${F.sans}`; const w2 = r.sub ? c.measureText(r.sub).width : 0; const w = Math.max(w1, w2);
      let x = lado === "der" ? X + G + (r.dx ?? 0) : lado === "izq" ? X - G - w + (r.dx ?? 0) : X - w / 2 + (r.dx ?? 0); x = lim(x, SEGURA.left - 30, SEGURA.right + 10 - w); y = lim(y, SEGURA.top, SEGURA.bottom);
      c.shadowColor = "rgba(4,7,8,.95)"; c.shadowBlur = 14; c.textBaseline = "middle"; c.textAlign = "left";
      if (Math.abs(y - Y) > 40 && lado !== "centro") { c.strokeStyle = "rgba(227,189,106,.7)"; c.lineWidth = 2; c.beginPath(); c.moveTo(X, Y); c.lineTo(X, y - Math.sign(y - Y) * 22); c.stroke(); }
      for (let i = 0; i < 2; i++) { c.font = `600 ${Math.round(33 * s)}px ${F.sans}`; c.fillStyle = r.color ?? C.hueso; c.fillText(r.txt, x, y); if (r.sub) { c.font = `500 ${Math.round(24 * s)}px ${F.sans}`; c.fillStyle = C.dorado; c.fillText(r.sub, x, y + 36 * s); } }
      c.restore();
    }
  });
};
