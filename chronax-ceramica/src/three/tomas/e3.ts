/** Escena 3. Tres vasijas de periodos distintos sobre una repisa: forma, material y decoración; después, comparación. */
import * as THREE from 'three';
import {cue} from '../../lib/cues';
import type {Camara, Escena, V3} from '../motor';
import {bloque, claves, curvas, entorno, foco, malla, mate, modelo, pbr, polvo, pon, pr, recorte, vasija, type Ctx} from '../util';

/** posición de cada vasija sobre la repisa */
export const POS3 = {botellon: -2.35, teoti: 0, jarra: 2.35} as const;
const corte = (s: number) => Math.round(s * 30) / 30 - 0.5 / 30;

export const camaraE3 = (t: number): Camara => {
	const M = corte(cue('s3', 'material'));
	const D = corte(cue('s3', 'decoracion'));
	const L = corte(cue('s3', 'linea'));
	const F = cue('s3', 'final');
	if (t < M) {
		const k = (t + 0.4) / (M + 0.4);
		return {p: [-3.5 + 1.1 * k, 1.75, 8.0 - 0.5 * k], m: [-2.35, 0.8, 0], fov: 32, ap: 0.09};
	}
	if (t < D) {
		const k = (t - M) / (D - M);
		return {p: [0.62 - 0.2 * k, 1.0 + 0.1 * k, 2.55 - 0.25 * k], m: [0.1, 0.42, 0.9], fov: 26, foco: 1.72 - 0.2 * k, ap: 0.05};
	}
	if (t < L) {
		const k = (t - D) / (L - D);
		return {p: [3.3 - 0.7 * k, 1.5 + 0.12 * k, 3.9 - 0.25 * k], m: [2.42 - 0.06 * k, 0.72 + 0.14 * k, 0.2], fov: 27, foco: 3.1, ap: 0.06};
	}
	const dist = 11.5;
	const x = claves(t, [[L, -2.55], [L + 1.45, -2.2], [L + 2.05, -0.15], [L + 3.0, 0.15], [L + 3.6, 2.2], [F, 2.5]], curvas.io);
	const k = pr(t, F - 0.1, F + 1.1, curvas.io);
	return {
		p: [x * (1 - k), 1.75 + 0.9 * k, dist + 10.9 * k - 0.05 * (t - L)] as V3,
		m: [x * (1 - k), 1.25 - 0.2 * k, 0] as V3,
		fov: 31,
		ap: 0.12,
	};
};

export const e3 = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.55;
	const [bot, teo, jar, pied, fondoM, geo, canto, extO, inte] = await Promise.all([
		vasija(c, 'botellon', {ext: {nor: 0.8, env: 1.2}}),
		vasija(c, 'teoti', {ext: {nor: 0.7, tinte: '#cdbfb4'}}),
		vasija(c, 'jarra', {ext: {nor: 0.7, env: 1.3}}),
		mate(c, 'adobe', {tinte: '#6a5b50', nor: 0.6}),
		mate(c, 'adobe', {tinte: '#58524c', nor: 1.0, rep: [6, 4]}),
		modelo(c, 'tep-olla'),
		pbr(c, 'canto', {nor: 1.2}),
		pbr(c, 'teoti', {}),
		pbr(c, 'interior', {}),
	]);
	bot.g.position.x = POS3.botellon;
	teo.g.position.x = POS3.teoti;
	jar.g.position.x = POS3.jarra;
	s.add(bot.g, teo.g, jar.g);
	const rep = malla(bloque(16, 0.7, 3.2, 21, 0.006, 0.3, 24), pied);
	rep.position.set(0, -0.36, 0);
	s.add(rep);
	const fondo = malla(new THREE.PlaneGeometry(50, 30), fondoM);
	fondo.position.set(0, 5, -7);
	s.add(fondo);
	// tepalcate con la pasta a la vista, delante de la jarra teotihuacana
	const te = new THREE.Group();
	for (const [k, m] of [['ext', extO], ['int', inte], ['canto', canto]] as const) te.add(malla(geo[`t09_${k}`] ?? geo[`t08_${k}`], m));
	te.position.set(0.12, 0.4, 0.98);
	te.rotation.set(0.25, -0.35, 1.32);
	te.scale.setScalar(0.95);
	s.add(te);

	const luces = new THREE.PointLight('#c9a88c', 70, 0, 2);
	luces.position.set(0, 1.5, -4.6);
	s.add(luces);
	const sol = pon(s, foco('#ffe3c2', 1900, [-7, 10, 8.5], [0, 0.6, 0], 0.46));
	s.add(recorte('#a9c4e6', 2.0, [7, 4, -6]), recorte('#ffb27a', 0.4, [6, 0, 6]));
	const pv = polvo(150, [10, 5, 5], [0, 1.8, 0.5], 8, 6, '#ffe0b8', 0.3);
	s.add(pv.p);
	const L = cue('s3', 'linea');
	return {
		escena: s,
		camara: camaraE3,
		sol: {luz: sol, radio: 0.9},
		cielo: {arriba: '#9aa3b2', abajo: '#5e4433', int: 0.6, centro: [0, 0.8, 0], radio: 5.5, minY: 0.25},
		grado: {exp: 1.15, vin: 0.65, bloom: 0.25, frio: 0.3, sat: 0.96},
		actualiza: (t) => {
			pv.u.t.value = t;
			te.visible = t < L;
			bot.g.rotation.y = 0.5 + t * 0.28;
			teo.g.rotation.y = 1.5 + t * 0.22;
			// la vertedera termina de perfil
			jar.g.rotation.y = t < L ? 0.5 + t * 0.2 : claves(t, [[L, -0.75], [L + 3.3, -0.5], [L + 5, 0]], curvas.io);
		},
	};
};
