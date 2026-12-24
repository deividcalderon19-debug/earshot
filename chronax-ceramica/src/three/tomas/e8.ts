/** Escena 8. Recorrido por las piezas y regreso al tepalcate de la primera escena. */
import * as THREE from 'three';
import {cue} from '../../lib/cues';
import type {Camara, Escena} from '../motor';
import {bloque, curvas, direccional, entorno, foco, haz, malla, mate, mix, modelo, pbr, polvo, pon, pr, recorte, triplanar, v3, vasija, type Ctx} from '../util';
import {excavacion, HEROE, piezasUrna} from './e1';
import {aplicaciones} from './e6';

export const e8a = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.55;
	const [urna, jar, tla, sah, pied, fondoM, mT] = await Promise.all([
		vasija(c, 'urna', {ext: {nor: 0.5, env: 1.2}}),
		vasija(c, 'jarra', {ext: {nor: 0.7, env: 1.3}}),
		vasija(c, 'tlaloc', {ext: {nor: 0.45}}),
		modelo(c, 'calado'),
		mate(c, 'adobe', {tinte: '#6a5b50', nor: 0.6}),
		mate(c, 'adobe', {tinte: '#58524c', nor: 1.0, rep: [6, 4]}),
		triplanar(c, 'tlaloc', {esc: 0.35, relieve: 0.03, rug: 0.82}),
	]);
	const pone = (g: THREE.Object3D, x: number, h: number, w: number, e = 1, ry = 0) => {
		const q = malla(bloque(w, h, w, 11 + x, 0.004, 0.3, 14), pied);
		q.position.set(x, h / 2 - 3, 0);
		s.add(q);
		g.position.set(x, h - 3, 0);
		g.scale.setScalar(e);
		g.rotation.y = ry;
		s.add(g);
	};
	pone(jar.g, -4.2, 2.5, 2.2, 1, -0.35);
	const T = new THREE.Group();
	tla.g.rotation.y = -Math.PI / 2;
	T.add(tla.g);
	aplicaciones(mT).forEach((x) => T.add(x.g));
	pone(T, -1.45, 2.7, 1.8, 1.08, 0.1);
	const S = new THREE.Group();
	const [me, mi, mc] = await Promise.all([pbr(c, 'sahumerio', {nor: 0.7, env: 1.2}), pbr(c, 'interior', {tinte: '#8a7464'}), pbr(c, 'canto', {tinte: '#8a6a58'})]);
	for (const k in sah) if (!k.startsWith('taco')) S.add(malla(sah[k], k.includes('int') ? mi : k.includes('canto') ? mc : me));
	S.children.forEach((x) => (x.position.y = 0.375));
	pone(S, 1.2, 2.9, 2.1, 1.05, 0.3);
	pone(urna.g, 4.45, 2.4, 3.2, 1, 0.6);
	const fondo = malla(new THREE.PlaneGeometry(80, 40), fondoM);
	fondo.position.set(0, 5, -7);
	const suelo = malla(new THREE.PlaneGeometry(80, 40), fondoM);
	suelo.rotation.x = -Math.PI / 2;
	suelo.position.y = -3;
	s.add(fondo, suelo);
	const sol = pon(s, foco('#ffe3c2', 1700, [-6, 9, 8.5], [0, 0.3, 0], 0.34));
	const luz = new THREE.PointLight('#c9a88c', 90, 0, 2);
	s.add(luz, recorte('#a9c4e6', 2.0, [7, 4, -6]));
	const pv = polvo(260, [24, 6, 6], [0, 1.6, 1], 8, 6, '#ffe0b8', 0.3);
	s.add(pv.p);
	const X = (t: number) => mix(-4.6, 4.3, pr(t, -0.4, cue('s8', 'fotos') + 0.15, (x) => x * 0.55 + curvas.io(x) * 0.45));
	const cielo = {arriba: '#9aa3b2', abajo: '#5e4433', int: 0.55, centro: [0, 0.3, 0] as [number, number, number], radio: 6, minY: 0.25};
	return {
		escena: s,
		camara: (t): Camara => {
			const x = X(t);
			return {p: [x - 0.7, 1.45, 8.2], m: [x + 0.05, 0.78, 0], fov: 36, ap: 0.13, foco: 8.1};
		},
		sol: {luz: sol, radio: 0.9},
		cielo,
		grado: {exp: 1.15, vin: 0.62, bloom: 0.25, frio: 0.3, sat: 0.97},
		porCuadro: (t) => {
			const x = X(t);
			sol.position.set(x - 6, 9, 8.5);
			sol.target.position.set(x + 0.2, 0.3, 0);
			sol.target.updateMatrixWorld();
			luz.position.set(x + 0.5, 0.8, -4.8);
			cielo.centro[0] = x;
		},
		actualiza: (t) => {
			pv.u.t.value = t;
			urna.g.rotation.y = 0.6 + t * 0.2;
		},
	};
};

export const e8b = async (c: Ctx): Promise<Escena> => {
	const {s} = await excavacion(c);
	const {P, barrido} = await piezasUrna(c);
	barrido.value = 9;
	s.environment = entorno(c, 'exterior');
	s.environmentIntensity = 0.3;
	s.fog = new THREE.Fog('#1a120c', 9, 24);
	const h = P.find((x) => x.id === HEROE)!;
	const az = Math.atan2(h.c.x, h.c.z);
	h.g.quaternion.setFromEuler(new THREE.Euler(-1.16, 0.2, 0.3, 'YXZ')).multiply(new THREE.Quaternion().setFromAxisAngle(v3(0, 1, 0), -az));
	h.g.position.set(0, 0.1, 0.02);
	s.add(h.g);
	const sol = pon(s, direccional('#ffb879', 7.4, [-9, 4.6, 5.2], [0, 0.4, 0], 5.2));
	s.add(recorte('#8fa9d6', 1.3, [6, 5, -7]), haz('#ffb070', 0.06, [-8, 6, 1], [0.6, -0.6, -0.5], 0.6, 3.2));
	const pv = polvo(240, [6, 4, 6], [0, 1.4, 0.5], 9, 5, '#ffcf96', 0.5);
	s.add(pv.p);
	const T = cue('s8', 'regreso');
	const N = cue('s8', 'negro');
	return {
		escena: s,
		camara: (t): Camara => {
			const k = pr(t, T - 0.3, T + 4.4, curvas.sua);
			return {p: [mix(-0.55, 0.35, k), mix(1.2, 2.3, k), mix(2.4, 4.7, k)], m: [0, mix(0.2, 0.42, k), 0], fov: 31, ap: 0.06};
		},
		sol: {luz: sol, radio: 0.7},
		cielo: {arriba: '#a8b6cf', abajo: '#d19a68', int: 0.85, centro: [0, 0.6, 0], radio: 5},
		grado: (t) => ({exp: 1.1, vin: 0.62, bloom: 0.35, frio: 0.35, sat: 0.95, negro: pr(t, N, N + 1.5, curvas.io)}),
		actualiza: (t) => {
			pv.u.t.value = t;
		},
	};
};
