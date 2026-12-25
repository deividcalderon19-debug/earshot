/** Geometría común a la malla 3D (React Three Fiber) y a los rótulos que Remotion dibuja encima. */
import bases from '../data/mapas.json';
import {Matrix4, Vector3, Vector4} from 'three';

export type BaseId = keyof typeof bases;
export const BASES = bases as Record<string, {w: number; h: number; asp: number; lo0: number; lo1: number; la0: number; la1: number; esfera: boolean; kmpx: number}>;
/** cámara: punto mirado, distancia, elevación sobre el horizonte y giro, en grados; t en segundos desde el inicio de la toma */
export type Cam = {t: number; ll: [number, number]; d: number; el?: number; az?: number};
export type Capa = {id: string; tipo?: 'region' | 'linea' | 'punteada' | 'flujo' | 'limite' | 'incierta'; c: string; en: number; dur?: number; hasta?: number; a?: number};
export type Rotulo = {ll: [number, number]; txt: string; en: number; hasta?: number; k?: 'ciudad' | 'region' | 'mar' | 'nota' | 'fecha'; dx?: number; dy?: number; c?: string};
export type Arco = {de: [number, number]; a: [number, number]; en: number; c: string; alto?: number};
export type Mapa = {base: BaseId; cam: Cam[]; capas?: Capa[]; rot?: Rotulo[]; arcos?: Arco[]; ex?: number; tinte?: [number, number, number]; marea?: boolean};

export const ANCHO = 10;
export const RADIO = 3;
export const FOV = 30;
const R = Math.PI / 180;
const my = (la: number) => Math.log(Math.tan(Math.PI / 4 + (la * R) / 2));

/** punto en el espacio de la escena; h en metros */
export const punto = (base: BaseId, lo: number, la: number, h = 0, ex = 1): Vector3 => {
	const b = BASES[base];
	if (b.esfera) {
		const r = RADIO + (h / 1000) * 0.012 * ex;
		return new Vector3(Math.cos(la * R) * Math.sin(lo * R), Math.sin(la * R), Math.cos(la * R) * Math.cos(lo * R)).multiplyScalar(r);
	}
	const u = (lo - b.lo0) / (b.lo1 - b.lo0);
	const v = (my(b.la1) - my(la)) / (my(b.la1) - my(b.la0));
	return new Vector3((u - 0.5) * ANCHO, (h / 1000) * relieve(base) * ex, (v - 0.5) * ANCHO * b.asp);
};
/** unidades de escena por kilómetro de altura */
export const relieve = (base: BaseId) => (({mundo: 0.012, norte: 0.035, mexico: 0.05, meso: 0.07, centro: 0.12, europa: 0.035}) as Record<string, number>)[base as string] ?? 0.05;

const suave = (x: number) => x * x * x * (x * (x * 6 - 15) + 10);
export const camara = (m: Mapa, t: number) => {
	const k = m.cam;
	let i = 0;
	while (i < k.length - 2 && t > k[i + 1].t) i++;
	const a = k[i];
	const b = k[Math.min(i + 1, k.length - 1)];
	const u = b.t > a.t ? Math.min(1, Math.max(0, (t - a.t) / (b.t - a.t))) : 1;
	const s = suave(u) * 0.75 + u * 0.25;
	const L = (x: number, y: number) => x + (y - x) * s;
	let dlo = b.ll[0] - a.ll[0];
	if (BASES[m.base].esfera && Math.abs(dlo) > 180) dlo -= Math.sign(dlo) * 360;
	return {lo: a.ll[0] + dlo * s, la: L(a.ll[1], b.ll[1]), d: Math.exp(L(Math.log(a.d), Math.log(b.d))), el: L(a.el ?? 55, b.el ?? 55), az: L(a.az ?? 0, b.az ?? 0)};
};
/** posición, objetivo y vector vertical */
export const pose = (m: Mapa, t: number) => {
	const c = camara(m, t);
	const p = punto(m.base, c.lo, c.la, 0, 1);
	if (BASES[m.base].esfera) {
		const n = p.clone().normalize();
		const este = new Vector3(0, 1, 0).cross(n).normalize();
		const norte = n.clone().cross(este);
		const el = (90 - c.el) * R;
		const dir = n.clone().multiplyScalar(Math.cos(el)).addScaledVector(norte, -Math.sin(el) * Math.cos(c.az * R)).addScaledVector(este, Math.sin(el) * Math.sin(c.az * R));
		return {ojo: p.clone().addScaledVector(dir, c.d), mira: p, arriba: norte};
	}
	const e = c.el * R;
	const g = c.az * R;
	return {ojo: p.clone().add(new Vector3(Math.sin(g) * Math.cos(e), Math.sin(e), Math.cos(g) * Math.cos(e)).multiplyScalar(c.d)), mira: p, arriba: new Vector3(0, 1, 0)};
};
/** desplaza el centro óptico hacia arriba para dejar sitio a los subtítulos */
export const ALZA = 0.13;
export const matriz = (m: Mapa, t: number, asp = 1080 / 1920) => {
	const {ojo, mira, arriba} = pose(m, t);
	const v = new Matrix4().lookAt(ojo, mira, arriba).setPosition(ojo).invert();
	const f = 1 / Math.tan((FOV * R) / 2);
	const [n, l] = [0.05, 80];
	const p = new Matrix4().set(f / asp, 0, 0, 0, 0, f, -ALZA, 0, 0, 0, (l + n) / (n - l), (2 * l * n) / (n - l), 0, 0, -1, 0);
	return {pv: p.clone().multiply(v), v, p, ojo};
};
export const proyecta = (m: Mapa, lo: number, la: number, t: number, h = 0) => {
	const {pv, ojo} = matriz(m, t);
	const q = punto(m.base, lo, la, h, m.ex ?? 1);
	const c = new Vector4(q.x, q.y, q.z, 1).applyMatrix4(pv);
	const vis = BASES[m.base].esfera ? Math.min(1, Math.max(0, (q.clone().normalize().dot(ojo.clone().sub(q).normalize()) - 0.08) * 5)) : 1;
	return {x: (c.x / c.w / 2 + 0.5) * 1080, y: (0.5 - c.y / c.w / 2) * 1920, w: c.w, vis: c.w > 0 ? vis : 0};
};
