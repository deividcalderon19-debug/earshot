/** Escena 7 · Fotografías de distintas generaciones suspendidas en el espacio; la cámara las recorre del siglo XIX al presente. */
import * as THREE from 'three';
import type {Escena, V3} from '../motor';
import {type Ctx, claves, curvas, entorno, foco, hoja, polvo, pon, pr, textura} from '../util';

type F = {img: string; prop: number; alto: number; p: V3; ry: number; rx?: number; rz?: number};
const Z = 3.0;
const FOTOS: F[] = [
	{img: 'mora', prop: 382 / 427, alto: 1.0, p: [-0.46, 1.95, 0.9], ry: 0.22, rz: 0.02},
	{img: 'alaman', prop: 696 / 668, alto: 0.95, p: [0.5, 1.12, 0.1], ry: -0.24, rz: -0.03},
	{img: 'nebel_plaza', prop: 1920 / 1439, alto: 0.95, p: [0.55, 2.35, -1.3], ry: -0.2, rz: 0.03},
	{img: 'sierra', prop: 1681 / 2000, alto: 1.2, p: [-0.6, 1.25, -2.1], ry: 0.26, rz: -0.02},
	{img: 'tren_estacion', prop: 2400 / 1713, alto: 0.95, p: [0.68, 1.75, -3.6], ry: -0.22, rz: 0.02},
	{img: 'zapata_1911', prop: 1484 / 2200, alto: 1.35, p: [-0.66, 1.75, -4.6], ry: 0.24, rz: 0.02},
	{img: 'juarez_1911', prop: 1676 / 2200, alto: 1.2, p: [0.62, 1.1, -5.9], ry: -0.24, rz: 0.02},
	{img: 'sinaia', prop: 1280 / 721, alto: 0.82, p: [-0.78, 1.0, -7.0], ry: 0.24, rz: -0.03},
	{img: 'jalapa_1903', prop: 1194 / 1108, alto: 1.05, p: [0.72, 2.2, -7.6], ry: -0.24, rz: -0.02},
	{img: 'm68_37', prop: 1920 / 1310, alto: 1.0, p: [-0.78, 2.1, -8.8], ry: 0.24, rz: 0.02},
	{img: 'm68_60', prop: 1920 / 1306, alto: 0.95, p: [0.78, 1.0, -9.6], ry: -0.24, rz: 0.02},
	{img: 'cdmx_2025', prop: 1152 / 1080, alto: 1.5, p: [0.0, 1.55, -13.6], ry: 0},
];

export const galeria = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.42;
	s.fog = new THREE.Fog('#0e0805', 7, 21);
	const borde = new THREE.MeshStandardMaterial({color: '#e9dcbd', roughness: 0.9});
	const G = await Promise.all(
		FOTOS.map(async (f, i) => {
			const g = new THREE.Group();
			const w = f.alto * f.prop;
			const b = 0.07;
			const m = new THREE.Mesh(new THREE.BoxGeometry(w + b * 2, f.alto + b * 2, 0.014), borde);
			const x = new THREE.Mesh(hoja(w, f.alto), new THREE.MeshStandardMaterial({map: await textura(c, `img/${f.img}.jpg`, true), roughness: 0.55}));
			x.position.z = 0.009;
			m.castShadow = m.receiveShadow = x.receiveShadow = true;
			g.add(m, x);
			g.position.set(...f.p);
			s.add(g);
			return {g, f, i};
		}),
	);
	const piso = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({color: '#1c100a', roughness: 0.38, metalness: 0.2}));
	piso.rotation.x = -Math.PI / 2;
	piso.position.y = -0.55;
	piso.receiveShadow = true;
	s.add(piso);
	const l = pon(s, foco('#ffdcae', 300, [-2.2, 8, 7], [0, 1.2, 0], 0.5, 1536, 0.9)) as THREE.SpotLight;
	const contra = new THREE.PointLight('#ffb870', 40, 14, 2);
	contra.position.set(0, 4.2, -13);
	s.add(contra);
	const {p, u} = polvo(260, [6, 5, 20], [0, 1.6, -6], 0.01, 21, '#ffdcae', 0.55);
	s.add(p);
	const cz = (t: number) => 4.6 - 13.9 * (1 - Math.pow(1 - Math.min(1, Math.max(0, (t - 5.3) / 4.5)), 1.6));
	return {
		escena: s,
		sol: {luz: l, radio: 0.5},
		cielo: {arriba: '#d8c3a4', abajo: '#4a2c1a', int: 0.6, centro: [0, 1, -4], radio: 9, tam: 1024, minY: 0.25},
		porCuadro: (t) => {
			const z = cz(t);
			l.position.set(-1.6, 7, z + 2.2);
			l.target.position.set(0, 1.1, z - Z - 1.6);
			l.target.updateMatrixWorld();
			contra.position.z = z - 7;
		},
		actualiza: (t) => {
			G.forEach(({g, f, i}) => {
				g.rotation.set((f.rx ?? 0) + 0.02 * Math.sin(t * 0.9 + i), f.ry + 0.035 * Math.sin(t * 0.7 + i * 1.7), (f.rz ?? 0) + 0.012 * Math.sin(t * 0.8 + i * 2.3));
				// las copias se apartan al paso de la cámara
				const cerca = pr(cz(t) - f.p[2], 3.0, 1.1, curvas.sua);
				g.position.x = f.p[0] + Math.sign(f.p[0]) * 1.5 * cerca;
				g.rotation.y += Math.sign(f.p[0]) * -0.5 * cerca;
				g.position.y = f.p[1] + 0.03 * Math.sin(t * 0.8 + i * 1.3);
			});
			u.t.value = t;
		},
		camara: (t) => {
			const z = cz(t);
			return {p: [0.12 * Math.sin(t * 0.8), 1.5 + 0.05 * Math.sin(t), z], m: [0.05 * Math.sin(t * 0.6), 1.52, z - 4], fov: 42, foco: claves(t, [[5.4, 3.6], [8.6, 3.4], [9.8, 4.3]], curvas.lin), ap: 0.022};
		},
		grado: {exp: 1.1, bloom: 0.35, vin: 0.6, frio: 0.12, sat: 0.85, contraste: 1.12},
	};
};
