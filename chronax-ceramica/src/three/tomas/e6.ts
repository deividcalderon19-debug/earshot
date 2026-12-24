/** Escena 6. Incisión, policromía, calado y pastillaje, cada técnica sobre su vasija. */
import * as THREE from 'three';
import cal from '../../data/calado.json';
import perf from '../../data/perfiles.json';
import {cue} from '../../lib/cues';
import {rng} from '../../lib/random';
import type {Camara, Escena, V3} from '../motor';
import {curvas, entorno, foco, malla, mate, mix, modelo, pbr, polvo, pon, pr, recorte, textura, triplanar, tubo, v3, vasija, type Ctx} from '../util';
import {mano} from './e5';

const perfil = (n: string) => (perf as unknown as Record<string, {ext: [number, number][]}>)[n].ext;
export const radio = (n: string, h: number) => {
	const p = perfil(n);
	let i = 1;
	while (i < p.length - 1 && p[i][1] < h) i++;
	const k = Math.min(1, Math.max(0, (h - p[i - 1][1]) / (p[i][1] - p[i - 1][1] || 1)));
	return mix(p[i - 1][0], p[i][0], k);
};

/** base común: peana y fondo de sala con luz rasante */
const sala = async (c: Ctx, r = 1.5) => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'museo');
	s.environmentIntensity = 0.5;
	const pied = await mate(c, 'adobe', {tinte: '#5b534c', nor: 0.9, rep: [6, 4]});
	const base = malla(new THREE.CylinderGeometry(r, r * 1.02, 0.6, 96), new THREE.MeshStandardMaterial({color: '#211b17', roughness: 0.6}));
	base.position.y = -0.3;
	const fondo = malla(new THREE.PlaneGeometry(50, 30), pied);
	fondo.position.set(0, 5, -7.5);
	s.add(base, fondo);
	const l = new THREE.PointLight('#c9a88c', 55, 0, 2);
	l.position.set(0.6, 1.6, -5);
	s.add(l, recorte('#a9c4e6', 1.8, [6, 4, -6]));
	const pv = polvo(110, [7, 5, 5], [0, 1.4, 0], 8, 6, '#ffe0b8', 0.3);
	s.add(pv.p);
	return {s, pv, base};
};
const CIELO = {arriba: '#9aa3b2', abajo: '#6a5040', int: 0.6, centro: [0, 0.8, 0] as V3, radio: 3.4, minY: 0.25};

/** a) incisión: una punta traza la greca escalonada en el barro crudo */
export const e6a = async (c: Ctx): Promise<Escena> => {
	const {s, pv} = await sala(c);
	const W = 2048;
	const H = 1024;
	const cv = document.createElement('canvas');
	cv.width = W;
	cv.height = H;
	const g = cv.getContext('2d', {willReadFrequently: false})!;
	const rel = new THREE.CanvasTexture(cv);
	rel.flipY = false;
	rel.wrapS = THREE.RepeatWrapping;
	const v = await vasija(c, 'vaso', {tex: 'cajete', ext: {tinte: '#e2cbb2', nor: 0.7}});
	const ext = v.ext;
	ext.map = await textura(c, 'tex/humedo-color.jpg', true, [3, 2]);
	ext.normalMap = await textura(c, 'tex/humedo-normal.jpg', false, [3, 2]);
	ext.roughnessMap = null;
	ext.roughness = 0.62;
	ext.onBeforeCompile = (sh) => {
		sh.uniforms.tR = {value: rel};
		sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vR;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvR=uv;');
		sh.fragmentShader = sh.fragmentShader
			.replace('#include <common>', '#include <common>\nvarying vec2 vR; uniform sampler2D tR;')
			.replace('#include <map_fragment>', '#include <map_fragment>\nfloat hR=texture2D(tR,vR).r-.5; diffuseColor.rgb*=1.+min(hR,0.)*1.1+max(hR,0.)*.35;')
			.replace(
				'#include <normal_fragment_maps>',
				'#include <normal_fragment_maps>\nvec3 sX=dFdx(-vViewPosition),sY=dFdy(-vViewPosition); vec3 R1=cross(sY,normal),R2=cross(normal,sX); float dT=dot(sX,R1)*faceDirection; float hh=texture2D(tR,vR).r; vec2 hx=dFdx(vR),hy=dFdy(vR); vec3 gT=sign(dT)*((texture2D(tR,vR+hx).r-hh)*R1+(texture2D(tR,vR+hy).r-hh)*R2); normal=normalize(abs(dT)*normal-.085*gT);',
			);
	};
	s.add(v.g);
	// recorrido: meandro escalonado y dos líneas guía, en coordenadas (u, v desde la base)
	const y0 = 0.42;
	const y1 = 0.78;
	const U0 = 0.02;
	const paso = 0.112;
	const P: [number, number][] = [];
	for (let i = 0; i < 5; i++) {
		const x = U0 + i * paso;
		const e = (y1 - y0) / 4;
		const a = paso / 8;
		P.push([x, y0]);
		for (let k = 0; k < 4; k++) P.push([x + a * k, y0 + e * (k + 1)], [x + a * (k + 1), y0 + e * (k + 1)]);
		P.push([x + a * 6.4, y1], [x + a * 6.4, y0 + e * 1.1], [x + a * 3.4, y0 + e * 1.1], [x + a * 3.4, y0 + e * 2.2], [x + a * 5, y0 + e * 2.2], [x + a * 5, y0 + e * 1.75]);
		P.push([NaN, NaN]);
		P.push([x + a * 6.4, y1], [x + a * 8, y1], [x + a * 8, y0]);
	}
	const seg: [number, number, number, number, number][] = [];
	let L = 0;
	for (let i = 1; i < P.length; i++) {
		if (Number.isNaN(P[i][0]) || Number.isNaN(P[i - 1][0])) continue;
		const d = Math.hypot((P[i][0] - P[i - 1][0]) * 4.7, (P[i][1] - P[i - 1][1]) * 2.4);
		seg.push([...P[i - 1], ...P[i], L] as [number, number, number, number, number]);
		L += d;
	}
	const punta = (q: number): [number, number] => {
		let i = seg.length - 1;
		while (i > 0 && seg[i][4] > q) i--;
		const z = seg[i];
		const d = Math.hypot((z[2] - z[0]) * 4.7, (z[3] - z[1]) * 2.4) || 1;
		const k = Math.min(1, (q - z[4]) / d);
		return [mix(z[0], z[2], k), mix(z[1], z[3], k)];
	};
	const px = (u: number, w: number): [number, number] => [(((u % 1) + 1) % 1) * W, (1 - w) * H];
	const traza = (q: number) => {
		g.fillStyle = 'rgb(128,128,128)';
		g.fillRect(0, 0, W, H);
		g.lineCap = g.lineJoin = 'round';
		const linea = (a: [number, number], b: [number, number]) => {
			for (const [w, col] of [[17, 'rgb(150,150,150)'], [9.5, 'rgb(96,96,96)'], [5.5, 'rgb(28,28,28)']] as [number, string][]) {
				g.lineWidth = w;
				g.strokeStyle = col;
				g.beginPath();
				g.moveTo(...px(...a));
				g.lineTo(...px(...b));
				g.stroke();
			}
		};
		for (const w of [y0 - 0.06, y0 - 0.09, y1 + 0.06, y1 + 0.09]) linea([0.0005, w], [0.9995, w]);
		for (const [w, col] of [[17, 'rgb(150,150,150)'], [9.5, 'rgb(96,96,96)'], [5.5, 'rgb(28,28,28)']] as [number, string][]) {
			g.lineWidth = w;
			g.strokeStyle = col;
			g.beginPath();
			for (const z of seg) {
				if (z[4] > q) break;
				const d = Math.hypot((z[2] - z[0]) * 4.7, (z[3] - z[1]) * 2.4) || 1;
				const k = Math.min(1, (q - z[4]) / d);
				g.moveTo(...px(z[0], z[1]));
				g.lineTo(...px(mix(z[0], z[2], k), mix(z[1], z[3], k)));
			}
			g.stroke();
		}
		rel.needsUpdate = true;
	};
	// punzón de hueso y virutas
	const pun = new THREE.Group();
	const hueso = malla(tubo([v3(0, 0, 0), v3(0, 0.5, 0.01), v3(0, 1.1, 0.03), v3(0, 1.75, 0.02)], (q) => 0.012 + 0.075 * Math.min(1, q * 3.4) ** 0.8 * (1 - 0.15 * q) * (q > 0.985 ? 0.4 : 1), 70, 18), await triplanar(c, 'canto', {esc: 1.2, relieve: 0.01, rug: 0.42, tinte: '#ffffff'}));
	pun.add(hueso);
	s.add(pun);
	const m = await mano(c);
	m.pose([['pinza', 1]]);
	s.add(m.g);
	const T = cue('s6', 'incision');
	const q = (t: number) => mix(0.18, 0.62, pr(t, T, T + 1.35, curvas.lin)) * L;
	const sol = pon(s, foco('#ffe3c2', 1500, [-7.5, 3.6, 4.6], [0, 0.9, 0], 0.3));
	const zt = perfil('vaso')[perfil('vaso').length - 1][1];
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - T) / 1.3;
			return {p: [mix(-0.5, 0.25, k), 1.35, mix(5.2, 4.8, k)], m: [0.04, 1.12, 0], fov: 29, ap: 0.075, foco: mix(4.45, 4.05, k)};
		},
		sol: {luz: sol, radio: 0.4},
		cielo: CIELO,
		grado: {exp: 1.15, vin: 0.62, bloom: 0.25, frio: 0.3},
		porCuadro: (t) => traza(q(t)),
		actualiza: (t) => {
			pv.u.t.value = t;
			const [u, w] = punta(q(t));
			const a = u * 2 * Math.PI; // ángulo en la malla (x = cos, z = -sen)
			const h = w * zt * 0.985 + 0.02;
			const R = radio('vaso', h) - 0.012;
			// la vasija se gira con la mano para que el trazo quede de frente
			const medio = U0 + paso * 5 * (q(t) / L);
			v.g.rotation.y = -Math.PI / 2 - medio * 2 * Math.PI + 0.12;
			const P3 = v3(Math.cos(a) * R, h, -Math.sin(a) * R).applyAxisAngle(v3(0, 1, 0), v.g.rotation.y);
			pun.position.copy(P3);
			pun.rotation.set(0.95, 0, -0.72);
			m.g.position.copy(P3).add(v3(1.05, 0.02, 1.45));
			const y = v3(-0.62, 0.28, -0.72).normalize();
			const z = v3(-0.72, -0.55, 0.35);
			z.addScaledVector(y, -z.dot(y)).normalize();
			m.g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(y.clone().cross(z), y, z));
		},
	};
};

/** b) policromía: las bandas aparecen al paso del pincel */
export const e6b = async (c: Ctx): Promise<Escena> => {
	const {s, pv} = await sala(c, 1.7);
	const [v, base] = await Promise.all([vasija(c, 'urna', {ext: {nor: 0.5, env: 1.2}}), textura(c, 'tex/barro-color.jpg', true, [3, 2])]);
	const uP = {value: 0};
	v.ext.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, {tB: {value: base}, uP});
		sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
		sh.fragmentShader = sh.fragmentShader
			.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform sampler2D tB; uniform float uP; float mP;')
			.replace(
				'#include <map_fragment>',
				`#include <map_fragment>
				float vv=1.-vMapUv.y; float ban=floor((vv-.38)*7.4); float fil=.012*sin(vMapUv.x*190.+ban*2.)+.010*sin(vMapUv.x*61.);
				float fr=uP-ban*.17; float ladoP=(vW.x+1.25)/2.5+fil*1.6; mP=smoothstep(0.,.02,fr-ladoP);
				if(vv<.36) mP=1.; diffuseColor.rgb=mix(texture2D(tB,vMapUv*vec2(3.,2.)).rgb*vec3(1.04,.93,.84),diffuseColor.rgb,mP); float fresco=mP*(1.-smoothstep(.0,.22,fr-ladoP));`,
			)
			.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.18,fresco); ');
	};
	s.add(v.g);
	const T = cue('s6', 'policromia');
	const sol = pon(s, foco('#ffe3c2', 1700, [-6.5, 5.5, 6], [0, 1.3, 0], 0.34));
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - T) / 1.3;
			return {p: [mix(0.9, 0.2, k), mix(2.4, 2.1, k), mix(6.6, 7.0, k)], m: [0, mix(1.62, 1.54, k), 0], fov: 32, ap: 0.1, foco: 5.9};
		},
		sol: {luz: sol, radio: 0.7},
		cielo: {...CIELO, centro: [0, 1.3, 0], radio: 4},
		grado: {exp: 1.15, vin: 0.62, bloom: 0.25, frio: 0.3},
		actualiza: (t) => {
			pv.u.t.value = t;
			v.g.rotation.y = 1.1 + (t - T) * 0.5;
			uP.value = mix(0.12, 1.95, pr(t, T - 0.25, T + 0.85, curvas.lin));
		},
	};
};

/** c) calado: los vanos se abren y dejan pasar la luz */
export const e6c = async (c: Ctx): Promise<Escena> => {
	const {s, pv} = await sala(c);
	const [g, ext, inte, canto] = await Promise.all([modelo(c, 'calado'), pbr(c, 'sahumerio', {nor: 0.7, env: 1.2}), pbr(c, 'interior', {tinte: '#8a7464'}), pbr(c, 'canto', {tinte: '#8a6a58'})]);
	const G = new THREE.Group();
	G.position.y = 0.375;
	const cen = (cal as unknown as {centros?: {c: V3}[]}).centros ?? (cal as unknown as {c: V3}[]);
	const T: {g: THREE.Group; d: THREE.Vector3; c: THREE.Vector3}[] = [];
	for (const k in g) {
		const mt = k.includes('int') ? inte : k.includes('canto') ? canto : ext;
		const x = malla(g[k], mt);
		const r = /^taco(\d+)_/.exec(k);
		if (r) {
			const i = +r[1];
			if (!T[i]) {
				const q = v3(...((Array.isArray(cen[i]) ? cen[i] : (cen[i] as {c: V3}).c) as V3));
				T[i] = {g: new THREE.Group(), d: q.clone().setY(0).normalize(), c: q};
				G.add(T[i].g);
			}
			T[i].g.add(x);
		} else G.add(x);
	}
	s.add(G);
	const dentro = new THREE.PointLight('#ffb060', 0, 0, 2);
	dentro.position.set(0, 0.95, 0);
	s.add(dentro);
	const T0 = cue('s6', 'calado');
	const sol = pon(s, foco('#ffe3c2', 1100, [-6.5, 5.5, 5.4], [0, 0.9, 0], 0.3));
	const cenV = v3(0, 0, 0);
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - T0) / 0.9;
			return {p: [mix(-0.6, 0.1, k), mix(1.95, 1.7, k), mix(5.9, 5.4, k)], m: [0, 1.04, 0], fov: 29, ap: 0.08, foco: mix(5.2, 4.7, k)};
		},
		sol: {luz: sol, radio: 0.7},
		cielo: CIELO,
		grado: {exp: 1.15, vin: 0.62, bloom: 0.4, frio: 0.3},
		actualiza: (t) => {
			pv.u.t.value = t;
			G.rotation.y = 0.4 + (t - T0) * 0.55;
			let ab = 0;
			T.forEach((x) => {
				cenV.copy(x.c).applyAxisAngle(v3(0, 1, 0), G.rotation.y);
				const an = Math.atan2(cenV.x, cenV.z);
				const u = Math.max(0, t - (T0 + 0.02 + (an + 1.6) * 0.13));
				ab += Math.min(1, u * 5);
				x.g.position.copy(x.c.clone().multiplyScalar(0)).addScaledVector(x.d, 1.5 * u);
				x.g.position.y = -3.2 * u * u;
				x.g.visible = u < 1.2;
			});
			dentro.intensity = (ab / Math.max(1, T.length)) * 11;
		},
	};
};

/** aplicaciones de barro para la efigie de Tláloc, a partir de la pieza 25 */
export const aplicaciones = (m: THREE.Material) => {
	const R = (h: number) => radio('tlaloc', h);
	/** punto sobre la pared: a = ángulo desde el frente (+z), h = altura, s = saliente */
	const P = (a: number, h: number, sal = 0) => v3(Math.sin(a) * (R(h) + sal), h, Math.cos(a) * (R(h) + sal));
	const L: {g: THREE.Object3D; d: THREE.Vector3}[] = [];
	const pon1 = (geo: THREE.BufferGeometry[], d: THREE.Vector3) => {
		const g = new THREE.Group();
		geo.forEach((x) => g.add(malla(x, m)));
		L.push({g, d: d.normalize()});
	};
	const rollo = (pts: THREE.Vector3[], r: number, pu = 0.1, cerr = false) => tubo(pts, (q) => (cerr ? r : r * Math.min(1, Math.sqrt(Math.max(0, 1 - Math.abs(2 * q - 1) ** (1 / pu)))) + 0.002), 60, 14, cerr, 3);
	for (const k of [-1, 1]) {
		const a0 = k * 0.62;
		const an = Array.from({length: 14}, (_, i) => {
			const w = (i / 14) * 6.283;
			return P(a0 + Math.cos(w) * 0.36, 1.52 + Math.sin(w) * 0.118, 0.03);
		});
		pon1([rollo(an, 0.036, 0.1, true)], v3(k * 0.7, 0.25, 1));
		const ojo = new THREE.SphereGeometry(0.052, 24, 18);
		ojo.scale(1, 1, 0.75);
		ojo.translate(...P(a0, 1.52, 0.018).toArray());
		pon1([ojo], v3(k * 0.7, 0.1, 1));
	}
	pon1([rollo([P(0, 1.62, 0.03), P(0, 1.5, 0.07), P(0, 1.39, 0.085)], 0.045, 0.12)], v3(0, 0.3, 1));
	// bigotera
	pon1([rollo([P(-0.95, 1.2, 0.035), P(-0.78, 1.29, 0.045), P(-0.35, 1.335, 0.055), P(0, 1.315, 0.06), P(0.35, 1.335, 0.055), P(0.78, 1.29, 0.045), P(0.95, 1.2, 0.035)], 0.047, 0.05)], v3(0, -0.1, 1));
	// colmillos
	for (const [a, l] of [[-0.42, 0.17], [-0.14, 0.13], [0.14, 0.13], [0.42, 0.17]]) pon1([tubo([P(a, 1.285, 0.045), P(a, 1.285 - l * 0.5, 0.05), P(a, 1.285 - l, 0.035)], (q) => mix(0.034, 0.010, q ** 1.5) * (q > 0.97 ? 0.5 : 1), 24, 12)], v3(a, -0.6, 1));
	// cintas verticales sobre el cuerpo
	for (const a of [-0.3, 0.3]) pon1([rollo([P(a * 0.6, 0.98, 0.03), P(a, 0.84, 0.03), P(a * 1.25, 0.66, 0.03), P(a * 0.9, 0.52, 0.03)], 0.04, 0.12)], v3(a, 0, 1));
	return L;
};

/** d) pastillaje */
export const e6d = async (c: Ctx): Promise<Escena> => {
	const {s, pv} = await sala(c, 1.2);
	const [v, m] = await Promise.all([vasija(c, 'tlaloc', {ext: {nor: 0.45}}), triplanar(c, 'tlaloc', {esc: 0.35, relieve: 0.03, rug: 0.82})]);
	const G = new THREE.Group();
	G.add(v.g);
	v.g.rotation.y = -Math.PI / 2;
	const ap = aplicaciones(m);
	ap.forEach((x) => G.add(x.g));
	s.add(G);
	const T = cue('s6', 'pastillaje');
	const r = rng(3);
	const giros = ap.map(() => [r() - 0.5, r() - 0.5, r() - 0.5]);
	const sol = pon(s, foco('#ffe3c2', 1300, [-6.5, 5.2, 4.8], [0, 1.1, 0], 0.3));
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - T + 0.1) / 1.6;
			return {p: [mix(0.75, -0.1, k), mix(1.75, 1.62, k), mix(3.9, 4.3, k)], m: [0, mix(1.48, 1.44, k), 0], fov: 30, ap: 0.07, foco: mix(3.55, 3.95, k)};
		},
		sol: {luz: sol, radio: 0.7},
		cielo: {...CIELO, centro: [0, 1, 0], radio: 3},
		grado: {exp: 1.15, vin: 0.62, bloom: 0.25, frio: 0.3},
		actualiza: (t) => {
			pv.u.t.value = t;
			G.rotation.y = 0.28 - (t - T) * 0.16;
			ap.forEach((x, i) => {
				const k = pr(t, T - 0.12 + i * 0.055, T + 0.36 + i * 0.055, curvas.cine);
				x.g.visible = k > 0.001;
				x.g.position.copy(x.d).multiplyScalar(1.5 * (1 - k) ** 1.4);
				const q = giros[i];
				x.g.rotation.set(q[0] * (1 - k) * 0.8, q[1] * (1 - k) * 0.8, q[2] * (1 - k) * 0.8);
			});
		},
	};
};
