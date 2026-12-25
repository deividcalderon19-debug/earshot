/** Escena 3 · Hojas volantes auténticas de 1911 (Imprenta de A. Vanegas Arroyo) caen una sobre otra mientras la luz se enrojece. */
import * as THREE from 'three';
import type {Escena} from '../motor';
import {type Ctx, claves, curvas, entorno, foco, hoja, polvo, pon, pr, textura} from '../util';

type Vuelo = {img: string; w: number; h: number; en: number; x: number; z: number; giro: number; vuelta: number; lado: number};
const V: Vuelo[] = [
	{img: 'hoja_juarez', w: 2.02, h: 3.02, en: 7.72, x: -0.38, z: 0.15, giro: 0.15, vuelta: 1.3, lado: -1},
	{img: 'hoja_orozco', w: 2.02, h: 3.0, en: 8.22, x: 0.42, z: -0.34, giro: -0.12, vuelta: -1.1, lado: 1},
	{img: 'hoja_madero', w: 2.1, h: 3.13, en: 8.78, x: 0.02, z: -0.1, giro: 0.045, vuelta: 1.6, lado: -1},
];

export const hojas = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'fuego');
	s.environmentIntensity = 0.3;
	const mesa = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({color: '#2a170c', roughness: 0.55}));
	mesa.rotation.x = -Math.PI / 2;
	mesa.receiveShadow = true;
	s.add(mesa);
	// papeles viejos bajo las hojas
	const doc = await textura(c, 'img/pagina_texto.jpg', true);
	[[-1.5, -1.9, 0.5], [1.6, 1.8, -0.4], [1.5, -2.2, 0.2], [-1.6, 2.1, -0.25], [0.1, 0, 0.9]].forEach(([x, z, r], i) => {
		const m = new THREE.Mesh(hoja(2.4, 3.3), new THREE.MeshStandardMaterial({map: doc, color: '#a88f6c', roughness: 0.95}));
		m.rotation.set(-Math.PI / 2, 0, r);
		m.position.set(x, 0.004 + i * 0.004, z);
		m.receiveShadow = true;
		s.add(m);
	});
	const H = await Promise.all(
		V.map(async (v, i) => {
			const g = hoja(v.w, v.h, 26, 26);
			const base = Float32Array.from(g.attributes.position.array);
			const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: await textura(c, `img/${v.img}.webp`, true), alphaTest: 0.5, roughness: 0.95, side: THREE.DoubleSide}));
			m.userData.proyecta = true;
			m.castShadow = m.receiveShadow = true;
			m.rotation.order = 'YXZ';
			s.add(m);
			return {v, g, base, m, y: 0.04 + i * 0.012};
		}),
	);
	const l = pon(s, foco('#ffd9a0', 170, [-4.2, 7.5, -3.4], [0, 0, 0], 0.62, 1536, 0.8)) as THREE.SpotLight;
	const {p, u} = polvo(120, [7, 5, 9], [0, 2.4, 0], 0.012, 4, '#ffb27a', 0.6);
	s.add(p);
	const dia = new THREE.Color('#ffdcaa');
	const rojo = new THREE.Color('#ff5a2c');
	return {
		escena: s,
		sol: {luz: l, radio: 0.35},
		cielo: {arriba: '#b9a99a', abajo: '#5a2a1a', int: 0.5, centro: [0, 0, 0], radio: 5, tam: 1024, minY: 0.35},
		actualiza: (t) => {
			for (const {v, g, base, m, y} of H) {
				const k = pr(t, v.en - 0.62, v.en, (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 2.2));
				m.visible = t > v.en - 0.62;
				const r = 1 - k;
				m.position.set(v.x + v.lado * 3.4 * r * r, y + 5.2 * r, v.z + 2.4 * r);
				m.rotation.set(-Math.PI / 2 + 0.9 * r, v.giro + v.vuelta * r, v.lado * 0.55 * r);
				const P = g.attributes.position;
				const as = pr(t, v.en - 0.1, v.en + 0.45, curvas.sal);
				for (let i = 0; i < P.count; i++) {
					const a = base[i * 3] / v.w;
					const b = base[i * 3 + 1] / v.h;
					P.setZ(i, r * (0.55 * Math.sin(a * 3.4 + t * 9 + v.en) * (0.4 + b) + 0.5 * b * b) + (1 - as) * 0.22 * (a * a + b * b) * k + 0.035 * Math.max(0, Math.abs(a * b) * 4 - 0.55));
				}
				P.needsUpdate = true;
				g.computeVertexNormals();
			}
			const c1 = pr(t, 7.4, 9.1, curvas.io);
			const par = 1 + c1 * (0.22 * Math.sin(t * 23) + 0.16 * Math.sin(t * 37.3 + 1) + 0.1 * Math.sin(t * 61));
			l.color.copy(dia).lerp(rojo, c1 * 0.82);
			l.intensity = 190 * par;
			u.t.value = t;
		},
		camara: (t) => ({p: claves(t, [[7.1, [0.5, 9.2, 2.0]], [9.5, [-0.1, 7.4, 1.35]]], curvas.sua), m: [0, 0, 0.22], fov: 37, ap: 0.05, rol: claves(t, [[7.1, -0.10], [9.5, 0.05]], curvas.lin)}),
		grado: {exp: 1.02, bloom: 0.3, vin: 0.75, frio: 0, sat: 0.95, contraste: 1.12},
	};
};
