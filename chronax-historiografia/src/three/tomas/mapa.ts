/** Escena 2 · El mapa de Disturnell (1847) se levanta en relieve. */
import * as THREE from 'three';
import datos from '../../data/mapas.json';
import type {Escena} from '../motor';
import {type Ctx, alturas, claves, curvas, direccional, entorno, polvo, pon, pr, textura} from '../util';

const {nx, nz, prop} = datos.mexico1847;
export const ANCHO = 20;
const FONDO = ANCHO / prop;

export const mapa = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.32;
	const tx = await textura(c, 'img/disturnell.jpg', true);
	tx.anisotropy = 8;
	const {g} = await alturas(c, 'mapas/mexico1847.bin', nx, nz, ANCHO, FONDO);
	const hoja = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: tx, roughness: 0.92}));
	hoja.castShadow = hoja.receiveShadow = true;
	s.add(hoja);
	const mesa = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({color: '#1a0f08', roughness: 0.6}));
	mesa.rotation.x = -Math.PI / 2;
	mesa.position.y = -0.05;
	mesa.receiveShadow = true;
	s.add(mesa);
	const sol = pon(s, direccional('#ffd9a4', 4.6, [-11, 7.5, -7], [0, 0, 2], 11, 2048)) as THREE.DirectionalLight;
	const {p, u} = polvo(140, [12, 5, 12], [0, 3.5, 4], 0.02, 9, '#ffdcae', 0.35);
	s.add(p);
	return {
		escena: s,
		sol: {luz: sol, radio: 0.9},
		cielo: {arriba: '#c9d2dd', abajo: '#7a5a3a', int: 0.95, centro: [-2, 0, 2], radio: 11, tam: 1024, minY: 0.3},
		actualiza: (t) => {
			hoja.scale.y = 0.02 + 0.78 * pr(t, -0.1, 1.9, curvas.io);
			u.t.value = t;
		},
		camara: (t) => ({
			p: claves(t, [[-0.5, [-3.6, 19.5, 9.5]], [3.3, [-1.0, 7.2, 12.0]]], curvas.sua),
			m: claves(t, [[-0.5, [-3.2, 0, -0.6]], [3.3, [-1.1, 0.2, 3.5]]], curvas.sua),
			fov: 38,
			ap: 0.09,
			rol: claves(t, [[-0.5, -0.07], [3.3, 0.015]], curvas.sua),
		}),
		grado: {exp: 1.02, bloom: 0.25, vin: 0.8, frio: 0.1, sat: 0.9, contraste: 1.12},
	};
};
