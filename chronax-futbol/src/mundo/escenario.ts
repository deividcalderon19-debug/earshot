import { lim } from "../lib/tiempo";
import { Motor, type Vista } from "./motor";
import { PLANOS, type Contexto, type Plano } from "./planos";
import { ESCALA_PX, entorno } from "./util";

/** Administra las vistas: prepara las que hacen falta y descarta las lejanas. */
export class Escenario {
  readonly motor: Motor; private ctx: Contexto; private vistas = new Map<string, Promise<Vista>>(); private listas = new Map<string, Vista>();
  constructor(canvas: HTMLCanvasElement, w: number, h: number, escala = 1, muestras = 4) { this.motor = new Motor(canvas, w, h, escala, muestras); ESCALA_PX.value = h / 1920; this.ctx = { render: this.motor.r, entorno: entorno(this.motor.r) }; }
  private activos(t: number): Plano[] {
    let i = PLANOS.findIndex((p) => t < p.fin); if (i < 0) i = PLANOS.length - 1; const p = PLANOS[i], q = PLANOS[i + 1];
    return q && t >= p.fin - q.entra / 2 ? [p, q] : i > 0 && t < p.ini + p.entra / 2 ? [PLANOS[i - 1], p] : [p];
  }
  async prepara(t: number) {
    await Promise.all(this.activos(t).map((p) => {
      if (!this.vistas.has(p.id)) this.vistas.set(p.id, p.crea(this.ctx).then((v) => { this.listas.set(p.id, v); return v; }));
      return this.vistas.get(p.id);
    }));
  }
  listo(t: number) { return this.activos(t).every((p) => this.listas.has(p.id)); }
  /** Dibuja el instante t y devuelve las vistas activas con su peso, para superponer los rótulos. */
  dibuja(t: number, cuadro: number): { v: Vista; peso: number }[] {
    const a = this.activos(t); const vs = a.map((p) => this.listas.get(p.id) as Vista);
    if (a.length === 2) { const e = a[1].entra, k = lim((t - (a[1].ini - e / 2)) / e); this.motor.dibuja(t, cuadro, vs[0], vs[1], k, a[1].destello ?? 0.35); return [{ v: vs[0], peso: lim(1 - 2.4 * k) }, { v: vs[1], peso: lim(2.4 * k - 1.4) }]; }
    this.motor.dibuja(t, cuadro, vs[0]); return [{ v: vs[0], peso: 1 }];
  }
  libera() { this.motor.libera(); }
}
