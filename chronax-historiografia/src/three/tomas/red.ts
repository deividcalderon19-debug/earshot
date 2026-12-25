/** Escena 6 · Red de disciplinas: la historia al centro; cada nodo se enciende cuando la voz lo nombra. */
import * as THREE from 'three';
import {rng} from '../../lib/random';
import {wordAt} from '../../lib/timeline';
import type {Camara, Escena, V3} from '../motor';
import {type Ctx, claves, curvas, entorno, foco, hoja, mix, polvo, pon, pr, textura, v3} from '../util';

export const NODOS: {id: string; nombre: string; p: V3; t: number; img: string; prop: number; ip: V3}[] = [
	{id: 'antro', nombre: 'Antropología', p: [-0.98, 1.08, 0.25], t: wordAt('s6', 'antropología'), img: 'img/huichol_1.jpg', prop: 959 / 1460, ip: [-1.02, 2.18, -1.0]},
	{id: 'socio', nombre: 'Sociología', p: [1.05, 0.78, -0.35], t: wordAt('s6', 'sociología'), img: 'img/mercado.jpg', prop: 2000 / 1166, ip: [1.12, 1.92, -1.5]},
	{id: 'econ', nombre: 'Economía', p: [0.98, -0.86, 0.35], t: wordAt('s6', 'economía'), img: 'img/orizaba_hilado.jpg', prop: 1185 / 1129, ip: [1.1, -1.95, -0.9]},
	{id: 'polit', nombre: 'Ciencia política', p: [-1.04, -1.0, -0.2], t: wordAt('s6', 'ciencia'), img: 'img/m68_44.jpg', prop: 1920 / 1255, ip: [-1.12, -2.02, -1.4]},
];
export const camaraRed = (t: number): Camara => {
	const a = claves(t, [[-0.5, -0.42], [6.4, 0.34]], curvas.lin);
	const R = claves(t, [[-0.5, 6.8], [1.8, 11.0], [6.4, 10.2]], curvas.sua);
	return {p: [Math.sin(a) * R, 0.1 + 0.3 * Math.sin(t * 0.4), Math.cos(a) * R], m: [0, -0.36, 0], fov: 37, ap: 0.05, foco: R - 0.2};
};

export const red = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 1.1;
	const r = rng(12);
	const laton = (col = '#b98a3c') => new THREE.MeshStandardMaterial({color: col, metalness: 1, roughness: 0.28, emissive: '#d9822b', emissiveIntensity: 0});
	const esf = new THREE.SphereGeometry(1, 40, 28);
	const nodo = (p: V3, R: number, m: THREE.Material) => {
		const x = new THREE.Mesh(esf, m);
		x.position.set(...p);
		x.scale.setScalar(R);
		x.castShadow = x.receiveShadow = true;
		s.add(x);
		return x;
	};
	const mc = laton('#8e2a20');
	mc.metalness = 0.75;
	const centro = nodo([0, 0, 0], 0.44, mc);
	const aros = [0.66, 0.76, 0.86].map((R, i) => {
		const a = new THREE.Mesh(new THREE.TorusGeometry(R, 0.012, 10, 90), laton());
		a.castShadow = true;
		a.rotation.set(0.6 + i * 0.9, i * 0.8, 0);
		s.add(a);
		return a;
	});
	type Cable = {cv: THREE.QuadraticBezierCurve3; g: THREE.TubeGeometry; n: number; t0: number; m: THREE.MeshStandardMaterial};
	const cable = (a: V3, b: V3, rad: number, t0: number, comba = 0.18): Cable => {
		const A = v3(...a);
		const B = v3(...b);
		const M = A.clone().add(B).multiplyScalar(0.5).add(v3((r() - 0.5) * comba * 2, (r() - 0.5) * comba * 2, (r() - 0.5) * comba * 2));
		const cv = new THREE.QuadraticBezierCurve3(A, M, B);
		const n = 40;
		const g = new THREE.TubeGeometry(cv, n, rad, 8, false);
		const m = new THREE.MeshStandardMaterial({color: '#a8793a', metalness: 0.9, roughness: 0.35, emissive: '#e8963a', emissiveIntensity: 0});
		const x = new THREE.Mesh(g, m);
		x.castShadow = true;
		s.add(x);
		return {cv, g, n, t0, m};
	};
	const ND = await Promise.all(
		NODOS.map(async (n) => {
			const m = laton();
			const x = nodo(n.p, 0.24, m);
			const aro = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.008, 8, 70), laton());
			aro.position.set(...n.p);
			s.add(aro);
			const w = n.prop > 1.3 ? 1.2 : n.prop > 1 ? 0.92 : 0.74;
			const h = w / n.prop;
			const G = new THREE.Group();
			const marco = new THREE.Mesh(new THREE.BoxGeometry(w + 0.09, h + 0.09, 0.02), new THREE.MeshStandardMaterial({color: '#e6d8b6', roughness: 0.9}));
			const f = new THREE.Mesh(hoja(w, h), new THREE.MeshStandardMaterial({map: await textura(c, n.img, true), roughness: 0.8}));
			f.position.z = 0.012;
			marco.castShadow = marco.receiveShadow = f.receiveShadow = true;
			G.add(marco, f);
			G.position.set(...n.ip);
			s.add(G);
			return {n, m, x, aro, G, cab: cable([0, 0, 0], n.p, 0.022, n.t - 0.45), hilo: cable(n.p, [n.ip[0], n.ip[1] - Math.sign(n.ip[1]) * h * 0.5, n.ip[2]], 0.007, n.t - 0.1, 0.05)};
		}),
	);
	// anillo entre disciplinas
	const anillo = [0, 1, 2, 3].map((i) => cable(NODOS[i].p, NODOS[(i + 1) % 4].p, 0.012, 5.1 + i * 0.12, 0.3));
	// constelación menor
	const men: V3[] = Array.from({length: 46}, () => {
		const a = r() * 6.283;
		const b = Math.acos(2 * r() - 1);
		const R = 1.9 + r() * 2.6;
		return [Math.sin(b) * Math.cos(a) * R * 0.8, Math.cos(b) * R * 1.15, Math.sin(b) * Math.sin(a) * R - 0.8];
	});
	const mm = laton('#8c6a34');
	mm.emissiveIntensity = 0.12;
	men.forEach((p) => nodo(p, 0.028 + r() * 0.045, mm));
	const L: number[] = [];
	const todos = [...men, ...NODOS.map((n) => n.p)];
	todos.forEach((p, i) => {
		todos
			.map((q, j) => [Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]), j])
			.sort((a, b) => a[0] - b[0])
			.slice(1, 4)
			.forEach(([, j]) => j > i && L.push(...p, ...todos[j]));
	});
	const lg = new THREE.BufferGeometry();
	lg.setAttribute('position', new THREE.Float32BufferAttribute(L, 3));
	s.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({color: '#7a5a30', transparent: true, opacity: 0.55})));
	// pulsos que viajan al centro
	const pulso = NODOS.map(() => {
		const x = new THREE.Mesh(new THREE.SphereGeometry(0.045, 14, 10), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffcf86').multiplyScalar(5)}));
		s.add(x);
		return x;
	});
	const fondo = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({color: '#2b1a10', roughness: 1}));
	fondo.position.z = -7;
	fondo.receiveShadow = true;
	s.add(fondo);
	const l = pon(s, foco('#ffdcae', 260, [-4.5, 6.5, 6.5], [0, 0, 0], 0.55, 1536, 0.9)) as THREE.SpotLight;
	const {p, u} = polvo(170, [9, 10, 8], [0, 0, 0], 0.012, 6, '#ffdcae', 0.5);
	s.add(p);
	return {
		escena: s,
		sol: {luz: l, radio: 0.4},
		cielo: {arriba: '#cdb79a', abajo: '#4a2c1a', int: 0.35, centro: [0, 0, 0], radio: 4.5, tam: 768, minY: 0.2},
		actualiza: (t) => {
			mc.emissiveIntensity = 0.18 + 0.12 * Math.sin(t * 2.1);
			centro.rotation.y = t * 0.3;
			aros.forEach((a, i) => a.rotation.set(0.6 + i * 0.9 + t * (0.25 + i * 0.1), i * 0.8 + t * 0.2, 0));
			ND.forEach((d, i) => {
				const k = pr(t, d.n.t - 0.12, d.n.t + 0.4, curvas.sal);
				const pul = Math.exp(-Math.max(0, t - d.n.t) * 2.2) * (t > d.n.t - 0.12 ? 1 : 0);
				d.m.emissiveIntensity = 0.30 * k + 1.3 * pul;
				d.x.scale.setScalar(0.17 + 0.09 * k + 0.05 * pul);
				d.aro.rotation.set(0.9 + t * 0.4, i + t * 0.5, 0);
				d.aro.scale.setScalar(0.6 + 0.4 * k);
				d.G.scale.setScalar(Math.max(0.001, k));
				d.G.position.z = d.n.ip[2] - (1 - k) * 1.2;
				const cm = camaraRed(t);
				d.G.lookAt(cm.p[0] * 0.8, d.n.ip[1] * 0.85, cm.p[2]);
				for (const q of [d.cab, d.hilo]) {
					q.g.setDrawRange(0, Math.floor(q.n * pr(t, q.t0, q.t0 + 0.55, curvas.io)) * 48);
					q.m.emissiveIntensity = 0.15 + 0.7 * pul;
				}
				const v = pr(t, d.n.t + 0.1, d.n.t + 0.95, curvas.io);
				pulso[i].visible = v > 0 && v < 1;
				pulso[i].position.copy(d.cab.cv.getPoint(mix(1, 0, v)));
			});
			anillo.forEach((q) => {
				q.g.setDrawRange(0, Math.floor(q.n * pr(t, q.t0, q.t0 + 0.6, curvas.io)) * 48);
				q.m.emissiveIntensity = 0.35;
			});
			u.t.value = t;
		},
		camara: camaraRed,
		grado: {exp: 1.12, bloom: 0.55, umbral: 0.95, vin: 0.7, frio: 0.12, sat: 0.95, contraste: 1.12},
	};
};
