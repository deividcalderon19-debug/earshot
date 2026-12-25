/** Colocación de los nombres sobre los mapas: evita cortes en el borde, choques entre sí y choques con la cédula. */
import {type Mapa, type Rotulo, proyecta} from './mapa';

type Cedula = {t: string; s?: string} | undefined;
type Lado = {izq: boolean; dy: number};
export type Caja = {x0: number; x1: number; y0: number; y1: number};
const LET = {ciudad: [29, 0.57], region: [44, 0.53], mar: [34, 0.45], nota: [26, 0.55], fecha: [84, 0.47]} as const;
const MARGEN = 44;
const HUECO = 18;
const ancho = (r: Rotulo) => { const [t, k] = LET[r.k ?? 'ciudad']; return r.txt.length * t * k; };
const cruce = (a: Caja, b: Caja, m = 6) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) + m) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) + m);
const paso = (x: number, a: number, b: number) => Math.min(1, Math.max(0, (x - a) / (b - a)));

/** caja que ocupa la cédula en la parte alta del mapa */
export const cajaCedula = (c: Cedula): Caja | null => {
	if (!c) return null;
	const [a, b] = [c.t.length * 35 * 0.55, (c.s ?? '').length * 29 * 0.54];
	return {x0: 0, x1: 92 + Math.min(800, Math.max(a, b)), y0: 0, y1: 304 + 42 * Math.ceil(a / 780) + (c.s ? 5 + 37 * Math.ceil(b / 780) : 0)};
};

const cajaDe = (r: Rotulo, x: number, y: number, l: Lado): Caja & {giro: number} => {
	const w = ancho(r);
	const h = LET[r.k ?? 'ciudad'][0] * 0.62;
	if ((r.k ?? 'ciudad') === 'ciudad') {
		const s = HUECO + Math.abs(r.dx ?? 0) * (((r.dx ?? 0) < 0) === l.izq ? 1 : 0);
		return {x0: l.izq ? x - s - w : x + s, x1: l.izq ? x - s : x + s + w, y0: y + l.dy - h, y1: y + l.dy + h, giro: 0};
	}
	const c = x + (r.dx ?? 0);
	const n = Math.min(1080 - MARGEN - w / 2, Math.max(MARGEN + w / 2, c)); // se arrima al borde en vez de cortarse
	return {x0: n - w / 2, x1: n + w / 2, y0: y + l.dy - h, y1: y + l.dy + h, giro: Math.abs(n - c)};
};

/** Un lado fijo por rótulo durante toda la toma, elegido sobre las posiciones que recorrerá en pantalla. */
const memoria = new Map<string, Lado[]>();
export const lados = (m: Mapa, id: string, fin: number): Lado[] => {
	const clave = `${id}:${fin.toFixed(2)}`;
	const ya = memoria.get(clave);
	if (ya) return ya;
	const R = m.rot ?? [];
	const T = Array.from({length: 14}, (_, i) => (fin * (i + 0.5)) / 14);
	const P = R.map((r) => T.map((t) => (t < r.en || (r.hasta !== undefined && t > r.hasta) ? null : proyecta(m, r.ll[0], r.ll[1], t))));
	const L: Lado[] = R.map((r) => ({izq: (r.dx ?? 0) < 0, dy: r.dy ?? 0}));
	const costo = (i: number, l: Lado) => {
		let c = 0;
		T.forEach((_, k) => {
			const p = P[i][k];
			if (!p || p.vis < 0.1 || p.x < 30 || p.x > 1050 || p.y < 330 || p.y > 1330) return;
			const a = cajaDe(R[i], p.x, p.y, l);
			c += Math.max(0, 24 - a.x0) * 60 + Math.max(0, a.x1 - 1056) * 60;
			R.forEach((q, j) => {
				const o = P[j][k];
				if (j === i || !o || o.vis < 0.1) return;
				c += cruce(a, cajaDe(q, o.x, o.y, L[j]));
				if ((q.k ?? 'ciudad') === 'ciudad') c += cruce(a, {x0: o.x - 10, x1: o.x + 10, y0: o.y - 10, y1: o.y + 10}, 4) * 2;
			});
		});
		return c;
	};
	for (let v = 0; v < 3; v++)
		R.forEach((r, i) => {
			const d0 = r.dy ?? 0;
			const ciudad = (r.k ?? 'ciudad') === 'ciudad';
			const op: Lado[] = ciudad ? [(r.dx ?? 0) < 0, (r.dx ?? 0) >= 0].flatMap((izq) => [d0, d0 - 18, d0 + 18, d0 - 32, d0 + 32].map((dy) => ({izq, dy}))) : [d0, d0 - 34, d0 + 34, d0 - 64, d0 + 64].map((dy) => ({izq: false, dy}));
			let mejor = Infinity;
			op.forEach((l, k) => {
				const c = costo(i, l) + (k ? 260 + 24 * Math.abs(l.dy - d0) : 0);
				if (c < mejor) { mejor = c; L[i] = l; }
			});
		});
	memoria.set(clave, L);
	return L;
};

/** posición y opacidad de un rótulo en el instante t */
export const coloca = (r: Rotulo, m: Mapa, t: number, l: Lado, ced: Caja | null) => {
	const p = proyecta(m, r.ll[0], r.ll[1], t);
	const c = cajaDe(r, p.x, p.y, l);
	const ciudad = (r.k ?? 'ciudad') === 'ciudad';
	let o = p.vis * paso(p.y, 330, 370) * (1 - paso(p.y, 1270, 1330));
	o *= ciudad ? paso(Math.min(p.x, 1080 - p.x), 6, 36) * paso(Math.min(c.x0, 1080 - c.x1), -30, 14) : 1 - paso(c.giro, 150, 220);
	if (ced && c.x0 < ced.x1 + 20) o *= paso((ciudad ? Math.min(c.y0, p.y - 10) : c.y0) - ced.y1, 4, 40);
	return {p, c, o};
};
