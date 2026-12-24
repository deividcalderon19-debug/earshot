/** Escena 4. Mapa de Mesoamérica modelado en barro; tres regiones y tres sitios. */
import * as THREE from 'three';
import dat from '../../data/relieve.json';
import {cue} from '../../lib/cues';
import type {Camara, Escena, V3} from '../motor';
import {claves, curvas, direccional, entorno, malla, polvo, pon, pr, recorte, textura, type Ctx} from '../util';

export const SITIOS = dat.sitios as unknown as Record<'teotihuacan' | 'treszapotes' | 'quauhtochco', V3>;

export const camaraE4 = (t: number): Camara => {
	const A = cue('s4', 'altiplano');
	const p = claves<V3>(t, [[-0.4, [2.4, 21, 14]], [A, [-1.4, 11.2, 7.6]], [cue('s4', 'golfo') + 0.6, [0.2, 11.7, 9.2]], [cue('s4', 'oaxaca') + 0.8, [0.35, 11.6, 9.7]], [9.2, [0.2, 12.3, 10.3]]], curvas.sua);
	const m = claves<V3>(t, [[-0.4, [1.0, 0, 0.2]], [A, [-1.5, 0.1, 0.3]], [cue('s4', 'golfo') + 0.6, [-0.05, 0.1, 0.6]], [cue('s4', 'oaxaca') + 0.8, [-0.08, 0.1, 0.95]], [9.2, [-0.12, 0.1, 0.85]]], curvas.sua);
	return {p, m, fov: 34, ap: 0.2, rol: claves(t, [[-0.4, -0.05], [A, 0.0]])};
};

export const e4 = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.6;
	const [map, nor, masc, bin] = await Promise.all([
		textura(c, 'tex/relieve-color.jpg', true),
		textura(c, 'tex/relieve-normal.jpg'),
		textura(c, 'tex/relieve-mascara.png'),
		fetch(c.url('modelos/relieve.bin')).then((r) => r.arrayBuffer()),
	]);
	const h = new Float32Array(bin);
	const {nx, nz, ancho, fondo} = dat;
	const g = new THREE.PlaneGeometry(ancho, fondo, nx - 1, nz - 1);
	g.rotateX(-Math.PI / 2);
	const p = g.attributes.position;
	const uv = g.attributes.uv;
	for (let i = 0; i < p.count; i++) {
		p.setY(i, h[i]);
		uv.setY(i, 1 - uv.getY(i));
	}
	g.computeBoundingSphere();
	const m = new THREE.MeshStandardMaterial({map, normalMap: nor, roughness: 1});
	// el mapa de normales ya contiene la pendiente: la normal geométrica se deja vertical
	const n = g.attributes.normal;
	for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0);
	m.normalScale.set(1, -1);
	const uR = {value: new THREE.Vector3()};
	const uT = {value: 0};
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, {tM: {value: masc}, uR, uT});
		sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vQ;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvQ=position;');
		sh.fragmentShader = sh.fragmentShader
			.replace('#include <common>', '#include <common>\nvarying vec3 vQ; uniform sampler2D tM; uniform vec3 uR; uniform float uT; vec3 mk; float bo;')
			.replace(
				'#include <map_fragment>',
				`#include <map_fragment>
				mk=texture2D(tM,vMapUv).rgb; vec3 k3=mk*uR; float k=max(k3.r,max(k3.g,k3.b)); vec3 e3=clamp(1.-abs(mk-.5)*3.2,0.,1.)*uR; bo=max(e3.r,max(e3.g,e3.b));
				float on=max(uR.r,max(uR.g,uR.b)); float mar=1.-smoothstep(.03,.12,vQ.y);
				vec3 gr=vec3(dot(diffuseColor.rgb,vec3(.3,.5,.2)));
				diffuseColor.rgb=mix(diffuseColor.rgb,gr*vec3(.62,.52,.46),on*(1.-k)*(1.-mar)*.72);
				vec3 tin=vec3(1.18,.80,.42)*k3.r+vec3(1.12,.52,.36)*k3.g+vec3(.92,.86,.66)*k3.b; diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*tin*1.55,min(k,1.));`,
			)
			.replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.92,.16,1.-smoothstep(.02,.10,vQ.y));')
			.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(1.,.72,.36)*bo*.85;');
	};
	s.add(malla(g, m));
	const sol = pon(s, direccional('#ffe0b8', 4.8, [-10, 6.0, -7], [0, 0, 1], 9.5));
	sol.shadow.normalBias = 0.03;
	s.add(recorte('#8fb0d6', 0.5, [7, 6, 6]));
	// marcadores: varilla luminosa
	const pin = Object.entries(SITIOS).map(([k, q]) => {
		const o = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 8), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffe2b0').multiplyScalar(2.2)}));
		const b = new THREE.Mesh(new THREE.SphereGeometry(0.055, 20, 14), o.material);
		s.add(o, b);
		return {k: k as keyof typeof SITIOS, q, o, b};
	});
	const pv = polvo(90, [14, 4, 12], [0, 2.5, 1], 12, 4, '#ffe0b8', 0.22);
	s.add(pv.p);
	const A = cue('s4', 'altiplano');
	const G = cue('s4', 'golfo');
	const O = cue('s4', 'oaxaca');
	return {
		escena: s,
		camara: camaraE4,
		sol: {luz: sol, radio: 0.7},
		cielo: {arriba: '#aebccd', abajo: '#c79c74', int: 0.75, centro: [0, 0.4, 1], radio: 8, tam: 1024, minY: 0.35},
		grado: {exp: 1.15, vin: 0.62, bloom: 0.3, umbral: 1.2, frio: 0.3},
		actualiza: (t) => {
			pv.u.t.value = t;
			uT.value = t;
			uR.value.set(pr(t, A, A + 0.7) , pr(t, G, G + 0.7), pr(t, O, O + 0.7));
			for (const x of pin) {
				const t0 = x.k === 'teotihuacan' ? A + 0.35 : x.k === 'treszapotes' ? G + 0.35 : G + 0.75;
				const k = pr(t, t0, t0 + 0.55, curvas.sal);
				const L = 0.55 * k + 0.001;
				x.o.visible = x.b.visible = k > 0;
				x.o.scale.y = L;
				x.o.position.set(x.q[0], x.q[1] + L / 2, x.q[2]);
				x.b.position.set(x.q[0], x.q[1] + L, x.q[2]);
			}
		},
	};
};
