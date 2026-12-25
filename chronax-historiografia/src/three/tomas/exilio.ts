/** Escena 4 · Travesía del Sinaia: de Sète a Veracruz, mayo-junio de 1939. */
import * as THREE from 'three';
import datos from '../../data/mapas.json';
import type {Escena, V3} from '../motor';
import {type Ctx, alturas, claves, curvas, direccional, entorno, mix3, polvo, pon, pr, textura, v3} from '../util';

const A = datos.atlantico;
const ANCHO = 26;
const FONDO = ANCHO / A.prop;
type Lugar = keyof typeof A.lugares;
const mundo = (l: Lugar, y = 0.05): V3 => [(A.lugares[l][0] - 0.5) * ANCHO, y, (A.lugares[l][1] - 0.5) * FONDO];
const RUTA: Lugar[] = ['sete', 'gibraltar', 'madeira', 'medio', 'sanjuan', 'yucatan', 'veracruz'];
const curva = new THREE.CatmullRomCurve3([v3(...mundo('sete')), v3((0.888 - 0.5) * ANCHO, 0.05, (0.405 - 0.5) * FONDO), ...RUTA.slice(1).map((l) => v3(...mundo(l)))], false, 'centripetal');
const avance = (t: number) => pr(t, 3.05, 5.75, curvas.io);
export const LUGARES = {espana: mundo('madrid', 0.25), sete: mundo('sete', 0.1), veracruz: mundo('veracruz', 0.1), mexico: mundo('mexico', 0.5)};
export const camaraExilio = (t: number) => {
	const k = avance(t);
	const q = curva.getPointAt(k);
	const fin = pr(t, 5.0, 6.3, curvas.sua);
	const lado = mix3([1.2, 7.4, 5.6], [1.3, 8.6, 6.0], fin);
	return {p: [q.x + lado[0], lado[1], q.z + lado[2]] as V3, m: [q.x - 0.7 + 0.2 * fin, 0, q.z + 0.15] as V3, fov: 38, ap: 0.07, rol: claves(t, [[2.8, 0.05], [6.2, -0.03]], curvas.lin)};
};

const barco = () => {
	const G = new THREE.Group();
	const M = (c: string, r = 0.5) => new THREE.MeshStandardMaterial({color: c, roughness: r});
	const casco = new THREE.Shape([[-1, 0.0], [-0.86, -0.15], [0.7, -0.15], [1.0, 0], [0.82, 0.13], [-0.9, 0.13]].map(([x, y]) => new THREE.Vector2(x, y)));
	const g = new THREE.ExtrudeGeometry(casco, {depth: 0.18, bevelEnabled: false});
	g.rotateX(-Math.PI / 2);
	const pon1 = (geo: THREE.BufferGeometry, m: THREE.Material, p: V3) => {
		const x = new THREE.Mesh(geo, m);
		x.position.set(...p);
		x.castShadow = x.receiveShadow = true;
		G.add(x);
	};
	pon1(g, M('#17120f'), [0, 0, 0]);
	pon1(new THREE.BoxGeometry(1.1, 0.10, 0.2), M('#e6d8b8'), [-0.05, 0.23, 0]);
	pon1(new THREE.BoxGeometry(0.75, 0.08, 0.17), M('#d8c8a4'), [0.02, 0.32, 0]);
	pon1(new THREE.CylinderGeometry(0.055, 0.06, 0.28, 16), M('#7c1f19'), [0.02, 0.48, 0]);
	for (const x of [-0.7, 0.62]) pon1(new THREE.CylinderGeometry(0.009, 0.013, 0.62, 8), M('#3a281a'), [x, 0.46, 0]);
	return G;
};

export const exilio = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.32;
	const tx = await textura(c, 'mapas/atlantico.jpg', true);
	tx.anisotropy = 8;
	const {g} = await alturas(c, 'mapas/atlantico.bin', A.nx, A.nz, ANCHO, FONDO);
	const hoja = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: tx, roughness: 0.9}));
	hoja.scale.y = 0.42;
	hoja.castShadow = hoja.receiveShadow = true;
	s.add(hoja);
	const mesa = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshStandardMaterial({color: '#2a180d', roughness: 0.6}));
	mesa.rotation.x = -Math.PI / 2;
	mesa.position.y = -0.05;
	mesa.receiveShadow = true;
	s.add(mesa);
	const N = 420;
	const linea = new THREE.TubeGeometry(curva, N, 0.032, 8, false);
	const ml = new THREE.Mesh(linea, new THREE.MeshStandardMaterial({color: '#8a1d16', roughness: 0.5, emissive: '#5a0d08', emissiveIntensity: 0.5}));
	ml.castShadow = true;
	s.add(ml);
	const b = barco();
	b.scale.setScalar(0.5);
	s.add(b);
	const disco = (p: V3) => {
		const d = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.05, 28), new THREE.MeshStandardMaterial({color: '#8a1d16', roughness: 0.4}));
		d.position.set(...p);
		d.castShadow = true;
		s.add(d);
	};
	disco(mundo('sete', 0.12));
	disco(mundo('veracruz', 0.12));
	const sol = pon(s, direccional('#ffdcab', 4.4, [-9, 9, -8], [0, 0, 0], 15, 2048)) as THREE.DirectionalLight;
	const {p, u} = polvo(160, [26, 4, 12], [0, 3, 2], 0.02, 3, '#ffdcae', 0.3);
	s.add(p);
	return {
		escena: s,
		sol: {luz: sol, radio: 0.9},
		cielo: {arriba: '#c9d2dd', abajo: '#7a5a3a', int: 0.95, centro: [0, 0, 0], radio: 14, tam: 1024, minY: 0.3},
		actualiza: (t) => {
			const k = avance(t);
			linea.setDrawRange(0, Math.floor(k * N) * 8 * 6);
			const q = curva.getPointAt(k);
			const d = curva.getTangentAt(k);
			b.position.set(q.x, 0.13 + 0.012 * Math.sin(t * 3.1), q.z);
			b.rotation.set(0.03 * Math.sin(t * 2.3), Math.atan2(-d.z, d.x), 0.02 * Math.sin(t * 2.9));
			u.t.value = t;
		},
		camara: camaraExilio,
		grado: {exp: 1.0, bloom: 0.25, vin: 0.8, frio: 0.1, sat: 0.92, contraste: 1.12},
	};
};
