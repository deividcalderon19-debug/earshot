import datos from "../data/timeline.json";

export type Palabra = { w: string; s: number; e: number; hl?: boolean };
export type Escena = { id: string; nombre: string; ini: number; fin: number; desde: number; cuadros: number; palabras: Palabra[] };
export type Sub = { s: number; e: number; lineas: string[]; palabras: Palabra[] };
export const TL = datos as { fps: number; duracion: number; cuadros: number; escenas: Escena[]; subs: Sub[] };

export const esc = (id: string): Escena => {
  const e = TL.escenas.find((x) => x.id === id);
  if (!e) throw new Error(`Escena desconocida: ${id}`);
  return e;
};
const norm = (s: string) => s.toLowerCase().replace(/[^\p{L}\d-]/gu, "");
/** Segundo en que empieza una palabra de la narración (n-ésima aparición en la escena). */
export const dice = (id: string, palabra: string, n = 1): number => {
  const hits = esc(id).palabras.filter((p) => norm(p.w) === norm(palabra));
  if (hits.length < n) throw new Error(`«${palabra}» no aparece ${n} veces en ${id}`);
  return hits[n - 1].s;
};
export const lim = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const suave = (x: number) => { const u = lim(x); return u * u * (3 - 2 * u); };
/** Rampa suave de 0 a 1 entre a y b. */
export const rampa = (t: number, a: number, b: number) => suave((t - a) / (b - a));
/** Aparece en a, se mantiene y desaparece en b. */
export const pulso = (t: number, a: number, b: number, d = 0.4) => Math.min(rampa(t, a, a + d), 1 - rampa(t, b - d, b));
export const mezcla = (a: number, b: number, k: number) => a + (b - a) * k;
export const azar = (sem: number) => {
  let s = sem >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let x = s; x = Math.imul(x ^ (x >>> 15), x | 1); x ^= x + Math.imul(x ^ (x >>> 7), x | 61); return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
};

/** Une intervalos separados por menos de `hueco` segundos: sirve para que un velo no parpadee entre dos textos seguidos. */
export const une = (xs: { ini: number; fin: number }[], hueco: number) => [...xs].sort((a, b) => a.ini - b.ini).reduce<{ ini: number; fin: number }[]>((r, x) => {
  const u = r[r.length - 1]; if (u && x.ini - u.fin < hueco) u.fin = Math.max(u.fin, x.fin); else r.push({ ini: x.ini, fin: x.fin }); return r;
}, []);
/** Opacidad de un velo: 1 dentro de cada intervalo, con entrada y salida graduales por fuera. */
export const velo = (t: number, xs: { ini: number; fin: number }[], d: number) => Math.max(0, ...xs.map((x) => Math.min(rampa(t, x.ini - d, x.ini), 1 - rampa(t, x.fin, x.fin + d))));

export type Toma = { id: string; escena: string; ini: number; fin: number; clip: number; estado: "doc" | "hip" | "pro" | "esq" };
import tomas from "../data/tomas.json";
export const TOMAS = tomas as Toma[];
export const toma = (id: string): Toma => { const x = TOMAS.find((q) => q.id === id); if (!x) throw new Error(`Toma desconocida: ${id}`); return x; };
