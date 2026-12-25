/** Escena 5 · Corredor universitario de los años sesenta con carteles y primeras planas (recreación digital). */
import * as THREE from 'three';
import {rng} from '../../lib/random';
import type {Escena} from '../motor';
import {type Ctx, claves, curvas, direccional, entorno, hoja, polvo, pon, textura} from '../util';

export const campus = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'exterior');
	s.environmentIntensity = 0.4;
	const r = rng(68);
	// muro de piedra volcánica a la derecha, mira hacia -x
	const L = 16;
	const muro = new THREE.Mesh(
		new THREE.BoxGeometry(0.4, 3.3, L),
		new THREE.MeshStandardMaterial({map: await textura(c, 'tex/piedra-color.jpg', true, [5.6, 1.15]), normalMap: await textura(c, 'tex/piedra-normal.jpg', false, [5.6, 1.15]), roughness: 0.92}),
	);
	muro.position.set(1.7, 1.65, -3);
	muro.castShadow = muro.receiveShadow = true;
	s.add(muro);
	const con = new THREE.MeshStandardMaterial({color: '#a99b85', roughness: 0.9});
	const losa = new THREE.Mesh(new THREE.BoxGeometry(6, 0.35, L), con);
	losa.position.set(-0.6, 3.45, -3);
	losa.castShadow = losa.receiveShadow = true;
	s.add(losa);
	for (let i = 0; i < 6; i++) {
		const k = new THREE.Mesh(new THREE.BoxGeometry(0.42, 3.3, 0.62), con);
		k.position.set(-2.4, 1.65, 3.6 - i * 2.7);
		k.castShadow = k.receiveShadow = true;
		s.add(k);
		const v = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.3, 0.3), con);
		v.position.set(-0.4, 3.15, 3.6 - i * 2.7);
		v.castShadow = v.receiveShadow = true;
		s.add(v);
	}
	const piso = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({color: '#8d7c66', roughness: 0.55}));
	piso.rotation.x = -Math.PI / 2;
	piso.receiveShadow = true;
	s.add(piso);
	const junta = new THREE.MeshStandardMaterial({color: '#5c4e3e', roughness: 0.9});
	for (let i = 0; i < 14; i++) {
		const j = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.004, 0.018), junta);
		j.position.set(-0.6, 0.001, 4 - i * 1.0);
		s.add(j);
	}
	for (const x of [-1.6, -0.6, 0.4]) {
		const j = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.004, L), junta);
		j.position.set(x, 0.001, -3);
		s.add(j);
	}
	// fondo: explanada al sol
	const f = new THREE.Mesh(new THREE.PlaneGeometry(30, 14), new THREE.MeshBasicMaterial({color: new THREE.Color('#e9cf9f').multiplyScalar(1.15)}));
	f.position.set(-2, 5, -17);
	s.add(f);
	const f2 = f.clone();
	f2.rotation.y = Math.PI / 2;
	f2.position.set(-14, 5, -4);
	s.add(f2);
	for (let i = 0; i < 7; i++) {
		const e = new THREE.Mesh(new THREE.BoxGeometry(1.2 + r() * 2, 2 + r() * 4, 0.5), new THREE.MeshStandardMaterial({color: '#b39b78', roughness: 1}));
		e.position.set(-9 + i * 2.6, 1.5, -15 - r());
		s.add(e);
	}
	// papeles pegados; y = altura del centro, z = posición en el muro
	const P: [string, number, number, number, number, number][] = [
		['recreaciones/plana_universal', 0.92, 1.27, 1.62, 2.62, 0.02], ['recreaciones/cartel_dialogo', 0.8, 1.12, 1.70, 1.62, -0.03],
		['recreaciones/cartel_presos', 0.92, 1.29, 1.62, 0.52, 0.015], ['recreaciones/plana_excelsior', 0.96, 1.33, 1.66, -0.62, -0.02],
		['recreaciones/cartel_libros', 0.92, 1.29, 1.60, -1.80, 0.025], ['recreaciones/pliego', 0.62, 0.87, 1.76, -2.80, -0.03],
		['recreaciones/cartel_presos', 0.8, 1.12, 1.62, -3.70, -0.02], ['recreaciones/cartel_dialogo', 0.8, 1.12, 1.62, -4.7, 0.03], ['recreaciones/cartel_libros', 0.8, 1.12, 1.62, -5.7, 0],
	];
	for (const [img, w, h, y, z, gi] of P) {
		const g = hoja(w, h, 14, 18);
		const p = g.attributes.position;
		const q = r() * 9;
		for (let i = 0; i < p.count; i++) {
			const a = p.getX(i) / w;
			const b = p.getY(i) / h;
			const esq = Math.max(0, Math.abs(a) + Math.abs(b) - 0.82);
			p.setZ(i, 0.012 + 0.006 * Math.sin(a * 9 + q) * Math.cos(b * 7 + q) + esq * esq * (b < 0 ? 1.6 : 0.4));
		}
		g.computeVertexNormals();
		const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: await textura(c, `${img}.jpg`, true), roughness: 0.95, side: THREE.DoubleSide}));
		m.userData.proyecta = true;
		m.castShadow = m.receiveShadow = true;
		m.position.set(1.5, y, z);
		m.rotation.set(0, -Math.PI / 2, 0);
		m.rotateZ(gi);
		s.add(m);
	}
	// volantes en el piso
	for (let i = 0; i < 16; i++) {
		const m = new THREE.Mesh(hoja(0.22, 0.31), new THREE.MeshStandardMaterial({map: await textura(c, i % 2 ? 'recreaciones/pliego.jpg' : 'recreaciones/cartel_libros.jpg', true), roughness: 0.95}));
		m.position.set(-1.9 + r() * 3.1, 0.004 + i * 0.0006, 2.4 - r() * 8);
		m.rotation.set(-Math.PI / 2, 0, r() * 6.28);
		m.receiveShadow = true;
		s.add(m);
	}
	const sol = pon(s, direccional('#ffd7a0', 6.4, [-14, 4.1, 4.6], [0, 0.6, -2], 8, 2048)) as THREE.DirectionalLight;
	s.add(new THREE.HemisphereLight('#d9cdb8', '#a07c54', 0.9));
	const {p, u} = polvo(130, [4, 3, 9], [-0.4, 1.6, -2], 0.007, 12, '#ffdcae', 0.5);
	s.add(p);
	return {
		escena: s,
		sol: {luz: sol, radio: 0.12},
		cielo: {arriba: '#cfd6dc', abajo: '#a08058', int: 2.1, centro: [0, 0, -2], radio: 8, tam: 1024, minY: 0.12},
		actualiza: (t) => {
			u.t.value = t;
		},
		camara: (t) => ({p: claves(t, [[4.5, [-1.25, 1.52, 5.2]], [7.8, [-1.05, 1.56, 1.9]]], curvas.sua), m: claves(t, [[4.5, [0.75, 1.42, 1.6]], [7.8, [1.1, 1.45, -1.3]]], curvas.sua), fov: 50, ap: 0.02}),
		grado: {exp: 1.3, bloom: 0.45, vin: 0.6, frio: 0.12, sat: 0.72, contraste: 1.12},
	};
};
