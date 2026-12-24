/** Escena 2. Recreación ilustrativa de una cocina y olla que se separa en tepalcates. */
import * as THREE from 'three';
import tep from '../../data/tep-olla.json';
import {cue} from '../../lib/cues';
import {rng} from '../../lib/random';
import type {Camara, Escena, V3} from '../motor';
import {bloque, claves, copias, curvas, direccional, entorno, foco, haz, leno, llamas, malla, mate, mix, modelo, pbr, piedra, polvo, pon, pr, recorte, ruidoV, terreno, tubo, v3, vasija, type Ctx} from '../util';

export const e2a = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'fuego');
	s.environmentIntensity = 0.35;
	const [tierra, adobe, piedraM, corteza, ollaA, ollaB, ollaC, caj, caj2, sah] = await Promise.all([
		mate(c, 'tierra', {tinte: '#c9b8a4', nor: 0.8}),
		mate(c, 'adobe', {tinte: '#c4bca4', nor: 1.1}),
		pbr(c, 'adobe', {tinte: '#7d7a76', nor: 1.2, env: 0.5}),
		mate(c, 'madera', {tinte: '#8b7666', nor: 1.6}),
		vasija(c, 'olla', {ext: {tinte: '#837a6c', rug: 0.95}}),
		vasija(c, 'olla', {ext: {tinte: '#b8b298'}}),
		vasija(c, 'olla', {tex: 'cajete', ext: {tinte: '#a8a084'}}),
		vasija(c, 'cajete', {ext: {tinte: '#c2b49a'}}),
		vasija(c, 'cajete', {ext: {tinte: '#a09880'}}),
		vasija(c, 'olla', {ext: {tinte: '#989078'}}),
	]);
	const {fbm} = ruidoV(4);
	s.add(malla(terreno(30, 26, 150, 130, (x, z) => fbm(x * 0.4, 0, z * 0.4) * 0.16 + fbm(x * 2, 1, z * 2) * 0.03, 0.2), tierra));
	// muro de adobe
	const r = rng(12);
	const hil: {p: V3; e: V3; r: V3; c: string}[] = [];
	const g0 = bloque(3.4, 1.0, 1.2, 9, 0.03, 0.22, 8);
	for (let j = 0; j < 14; j++)
		for (let i = -5; i <= 5; i++) hil.push({p: [i * 3.55 + (j % 2) * 1.77 + (r() - 0.5) * 0.12, 0.5 + j * 1.1, -7.2 + (r() - 0.5) * 0.12], e: [1, 1, 1], r: [0, (r() - 0.5) * 0.04, (r() - 0.5) * 0.02], c: ['#d9c4a8', '#cbb191', '#e2cfb4', '#bfa588'][Math.floor(r() * 4)]});
	s.add(copias(g0, adobe, hil));
	const mort = malla(new THREE.PlaneGeometry(44, 18), adobe);
	mort.position.set(0, 8, -6.85);
	s.add(mort);
	// horcones, viga y varas del techo
	for (const x of [-4.6, 5.4]) s.add(malla(leno([x, -0.2, -5.9], [x + 0.15, 15, -5.9], 0.42, 5 + x), corteza));
	s.add(malla(leno([-11, 12.3, -5.6], [11, 12.6, -5.6], 0.4, 41), corteza));
	// fogón de tres piedras
	const pz = piedra(3, 4, 0.22, 0.4);
	for (let i = 0; i < 3; i++) {
		const a = 0.5 + (i * Math.PI * 2) / 3;
		const p = malla(pz, piedraM);
		p.position.set(-0.75 + Math.cos(a) * 1.12, 0.42, 0.2 + Math.sin(a) * 1.12);
		p.scale.set(0.62, 0.8, 0.6);
		p.rotation.set(0.2 * i, i * 2.1, 0.1);
		s.add(p);
	}
	const brasa = new THREE.MeshStandardMaterial({map: corteza.map, color: '#6b4a38', emissive: '#ff4a10', emissiveIntensity: 1.2, emissiveMap: corteza.map, roughness: 1});
	const L = [
		[[-3.4, 0.22, 1.2], [-0.9, 0.42, 0.3]],
		[[1.7, 0.2, 1.9], [-0.5, 0.4, 0.3]],
		[[0.9, 0.2, -2.2], [-0.7, 0.45, 0.1]],
		[[-2.2, 0.2, -1.6], [-0.9, 0.5, 0.1]],
	] as [V3, V3][];
	L.forEach(([a, b], i) => s.add(malla(leno(a, b, 0.17, 60 + i), corteza)));
	s.add(copias(piedra(8, 2, 0.3, 0.6), brasa, Array.from({length: 46}, () => ({p: [-0.75 + (r() - 0.5) * 1.3, 0.14 + r() * 0.16, 0.2 + (r() - 0.5) * 1.3] as V3, e: 0.07 + r() * 0.12, r: [r() * 6, r() * 6, 0] as V3}))));
	const pone = (g: THREE.Object3D, p: V3, e: number, ry = 0, rz = 0) => {
		g.position.set(...p);
		g.scale.setScalar(e);
		g.rotation.set(0, ry, rz);
		s.add(g);
	};
	pone(ollaA.g, [-0.75, 0.98, 0.2], 1.3, 0.4);
	pone(ollaB.g, [3.15, 0, -4.5], 2.55, 1);
	pone(sah.g, [0.4, 0, -5.15], 2.05, 2.2);
	pone(ollaC.g, [5.6, 0, -3.4], 1.75, 3);
	pone(caj.g, [2.0, 0.02, 1.0], 1.35, 0);
	pone(caj2.g, [-3.4, 0.02, -2.6], 1.5, 2);
	// frijol en el cajete
	const nF = 150;
	s.add(
		copias(
			new THREE.SphereGeometry(1, 10, 8),
			new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.35}),
			Array.from({length: nF}, () => {
				const a = r() * 6.283;
				const d = Math.sqrt(r()) * 0.7;
				return {p: [2.0 + Math.cos(a) * d, 0.62 + (1 - d) * 0.14 + r() * 0.07, 1.0 + Math.sin(a) * d] as V3, e: [0.085, 0.05, 0.055] as V3, r: [r() * 3, r() * 6, r() * 3] as V3, c: ['#2a1512', '#3a1c16', '#4c241a', '#1d1210'][Math.floor(r() * 4)]};
			}),
		),
	);
	// metate con mano
	const met = new THREE.Group();
	met.add(malla(bloque(2.7, 0.3, 1.5, 7, 0.03, 0.4, 14), piedraM));
	for (const [x, z] of [[-1, 0], [0.95, 0.5], [0.95, -0.5]]) {
		const q = malla(bloque(0.3, x < 0 ? 0.95 : 0.6, 0.3, 3, 0.03, 0.4, 5), piedraM);
		q.position.set(x, x < 0 ? -0.45 : -0.3, z);
		met.add(q);
	}
	const mano = malla(tubo([v3(0.15, 0.32, -1.05), v3(0.17, 0.33, 0), v3(0.15, 0.32, 1.05)], (q) => 0.17 * Math.sqrt(Math.max(0, 1 - (2 * q - 1) ** 8)) + 0.001, 40, 14), piedraM);
	met.add(mano);
	met.position.set(-1.9, 0.98, 3.7);
	met.rotation.set(0, 0.35, -0.13);
	s.add(met);
	// petate
	const cv = document.createElement('canvas');
	cv.width = cv.height = 512;
	const x2 = cv.getContext('2d')!;
	for (let i = 0; i < 16; i++)
		for (let j = 0; j < 16; j++) {
			const k = Math.floor((i + j) / 2) % 2;
			x2.fillStyle = `rgb(${(k ? 178 : 150) + r() * 26},${(k ? 142 : 116) + r() * 22},${(k ? 88 : 70) + r() * 16})`;
			x2.fillRect(i * 32, j * 32, 32, 32);
			x2.fillStyle = 'rgba(30,18,8,.55)';
			if (k) x2.fillRect(i * 32, j * 32, 32, 3);
			else x2.fillRect(i * 32, j * 32, 3, 32);
		}
	const tx = new THREE.CanvasTexture(cv);
	tx.wrapS = tx.wrapT = THREE.RepeatWrapping;
	tx.colorSpace = THREE.SRGBColorSpace;
	const pet = malla(terreno(4.6, 3.4, 40, 30, (x, z) => 0.05 + fbm(x * 0.8, 5, z * 0.8) * 0.08, 0.5), new THREE.MeshLambertMaterial({map: tx, side: THREE.DoubleSide}));
	pet.position.set(3.2, 0.08, 0.7);
	pet.rotation.y = 0.35;
	s.add(pet);

	const fg = llamas(34, {centro: [-0.75, 0.25, 0.2], radio: 0.8, alto: 1.7, tam: 1.15, vel: 1.15, sem: 5, op: 0.5});
	const hu = llamas(16, {centro: [-0.75, 2.9, 0.1], radio: 0.4, alto: 6, tam: 1.7, vel: 0.17, sem: 8, humo: true, color: '#a79685', op: 0.32});
	s.add(fg.x, hu.x);
	const lum = new THREE.PointLight('#ffad6c', 30, 0, 2);
	lum.position.set(-0.75, 0.9, 1.0);
	s.add(lum);
	const sol = pon(s, direccional('#ffd9a8', 5.2, [9, 13, 6.5], [0.5, 1, -2.5], 8.5));
	s.add(haz('#ffd29a', 0.10, [8.5, 14, 2], [0.4, -0.5, -3], 0.8, 2.6), haz('#ffd29a', 0.07, [10.5, 14, 0], [2.4, -0.5, -4.5], 0.5, 1.7));
	const pv = polvo(200, [12, 8, 8], [1, 4, -1.5], 9, 3, '#ffdca8', 0.5);
	s.add(pv.p);
	const F = cue('s2', 'almacenar');
	return {
		escena: s,
		camara: (t) => {
			const k = pr(t, F - 0.65, F + 0.35, curvas.io);
			const a = (t - 3) / 3.2;
			const p: V3 = [mix(-2.3, 0.3, a) + k * 0.6, 3.7 + a * 0.3, 11.6 - a * 1.1];
			const m: V3 = [mix(-0.75, -0.2, a) + k * 0.9, 1.9 + k * 0.3, 0];
			return {p, m, fov: 40, foco: mix(11.0, 15.2, k), ap: 0.2};
		},
		sol: {luz: sol, radio: 0.9},
		cielo: {arriba: '#8fa0b5', abajo: '#857058', int: 0.85, centro: [0, 2, -1], radio: 9, tam: 1024},
		grado: {exp: 1.05, vin: 0.6, bloom: 0.4, umbral: 1.2, frio: 0.45, sat: 0.84},
		actualiza: (t) => {
			fg.u.t.value = t;
			hu.u.t.value = t;
			pv.u.t.value = t;
			lum.intensity = 27 + 5 * Math.sin(t * 13) + 4 * Math.sin(t * 21.7 + 1) + 3 * Math.sin(t * 34);
			lum.position.x = -0.75 + 0.05 * Math.sin(t * 17);
		},
	};
};

export const camaraE2b = (t: number): Camara => {
	const B = cue('s2', 'rompe');
	return {
		p: claves<V3>(t, [[7.8, [0, 1.9, 7.4]], [B, [0.25, 1.7, 6.6]], [B + 1.3, [-0.2, 2.1, 10.4]], [13.6, [0.3, 2.0, 11.4]]], curvas.sua),
		m: claves<V3>(t, [[7.8, [0, 0.72, 0]], [B, [0, 0.78, 0]], [B + 1.3, [0, 0.8, 0]], [13.6, [0, 0.85, 0]]], curvas.sua),
		fov: 32,
		ap: 0.1,
	};
};

export const e2b = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.5;
	const [geo, ext, inte, canto, pied] = await Promise.all([modelo(c, 'tep-olla'), pbr(c, 'olla', {nor: 0.8}), pbr(c, 'interior'), pbr(c, 'canto'), mate(c, 'adobe', {tinte: '#4a413a'})]);
	const g = new THREE.Group();
	const r = rng(5);
	const P = tep.map((d) => {
		const n = `t${String(d.id).padStart(2, '0')}`;
		const q = new THREE.Group();
		for (const k of ['ext', 'int', 'canto']) if (geo[`${n}_${k}`]) q.add(malla(geo[`${n}_${k}`], k === 'canto' ? canto : k === 'int' ? inte : ext));
		g.add(q);
		const cc = v3(d.c[0], d.c[1], d.c[2]);
		const f = cc.clone().sub(v3(0, 0.75, 0));
		return {q, cc, f, eje: v3(r() - 0.5, r() - 0.5, r() - 0.5).normalize(), w: (0.4 + r() * 0.8) * (r() < 0.5 ? -1 : 1), k: 0.8 + r() * 0.5};
	});
	s.add(g);
	const base = malla(new THREE.CylinderGeometry(1.5, 1.55, 0.5, 96), new THREE.MeshStandardMaterial({color: '#1b1613', roughness: 0.55}));
	base.position.y = -0.27;
	s.add(base);
	const fondo = malla(new THREE.PlaneGeometry(60, 40), pied);
	fondo.position.set(0, 5, -9);
	s.add(fondo);
	const fondoL = new THREE.PointLight('#c98a5c', 60, 0, 2);
	fondoL.position.set(0, 2.2, -5.5);
	s.add(fondoL);
	const sol = pon(s, foco('#ffe0ba', 900, [-6, 8.5, 6.5], [0, 0.6, 0], 0.34));
	s.add(recorte('#a9c4e6', 1.9, [6, 3.5, -6]), recorte('#ff9d5a', 0.35, [5, -1, 4]));
	const pv = polvo(170, [7, 5, 6], [0, 1.4, 0], 8, 8, '#ffe0b8', 0.35);
	s.add(pv.p);
	const nG = 260;
	const gra = new THREE.InstancedMesh(piedra(7, 1, 0.35), canto, nG);
	gra.frustumCulled = false;
	gra.castShadow = true;
	const gr = Array.from({length: nG}, () => {
		const a = r() * 6.283;
		const h = r() * 1.4;
		return {d: v3(Math.cos(a), (h - 0.6) * 0.9, Math.sin(a)), h, e: 0.006 + r() ** 5 * 0.04, k: 0.4 + r() * 1.6, w: r() * 8};
	});
	s.add(gra);
	const B = cue('s2', 'rompe');
	const M = new THREE.Matrix4();
	const Q = new THREE.Quaternion();
	const Y = v3(0, 1, 0);
	const V = v3(0, 0, 0);
	return {
		escena: s,
		camara: camaraE2b,
		sol: {luz: sol, radio: 0.8},
		cielo: {arriba: '#8d93a0', abajo: '#5a4030', int: 0.55, centro: [0, 0.8, 0], radio: 4},
		grado: {exp: 1.1, vin: 0.7, bloom: 0.25, frio: 0.3},
		actualiza: (t) => {
			pv.u.t.value = t;
			g.rotation.y = -0.6 + (t - 7.8) * 0.62;
			const u = Math.max(0, t - B);
			// impulso corto y deriva lenta, sin gravedad: lectura de despiece, no de accidente
			const d = 0.74 * (1 - Math.exp(-u * 2.6)) + 0.055 * u;
			for (const x of P) {
				x.q.position.copy(x.cc).addScaledVector(x.f, d * x.k);
				x.q.quaternion.setFromAxisAngle(x.eje, x.w * d * 0.85);
			}
			g.position.y = 0.22 * pr(t, B, B + 1.6, curvas.sal);
			for (let i = 0; i < nG; i++) {
				const q = gr[i];
				const D = (1 - Math.exp(-u * 3)) * q.k;
				V.copy(q.d).multiplyScalar(0.95 + D).applyAxisAngle(Y, g.rotation.y);
				V.y += 0.7 - 0.25 * u * u * 0.6;
				Q.setFromAxisAngle(Y, q.w + u * 3);
				const e = u > 0 ? q.e : 0;
				gra.setMatrixAt(i, M.compose(V, Q, v3(e, e, e)));
			}
			gra.instanceMatrix.needsUpdate = true;
		},
	};
};
