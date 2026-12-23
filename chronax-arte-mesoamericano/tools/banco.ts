// Banco de pruebas: dibuja instantes sueltos fuera de Remotion.
import { fijaRutas } from "../src/mundo/recursos";
import { Escenario } from "../src/mundo/escenario";
fijaRutas((r) => "/public/" + r);
const c = document.querySelector("canvas") as HTMLCanvasElement; const q = new URLSearchParams(location.search);
const W = Number(q.get("w") ?? 540), H = Math.round((W * 16) / 9); c.width = W; c.height = H;
const e = new Escenario(c, W, H, Number(q.get("e") ?? 1), Number(q.get("m") ?? 4));
Object.assign(window, { rot: async (t: number) => { await e.prepara(t); const v = e.dibuja(t, 0)[0].v; return v.rotulos.filter((r) => r.alfa > 0.05).map((r) => { const p = r.pos.clone().project(v.camera); return `${r.txt}:${((p.x + 1) / 2).toFixed(2)},${((1 - p.y) / 2).toFixed(2)}`; }).join("  "); }, cuadro: async (t: number) => { const a = performance.now(); await e.prepara(t); const b = performance.now(); e.dibuja(t, Math.round(t * 30)); const g = e.motor.r.getContext(); const px = new Uint8Array(4); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); return [Math.round(b - a), Math.round(performance.now() - b), e.motor.r.info.render.triangles]; } });
