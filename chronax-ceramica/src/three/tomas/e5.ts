/** Escena 5. Modelado manual, molde de dos valvas, enrollado y cocción al aire libre. */
import * as THREE from 'three';
import perf from '../../data/perfiles.json';
import {cue} from '../../lib/cues';
import {rng} from '../../lib/random';
import type {Camara, Escena, V3} from '../motor';
import {bloque, copias, curvas, direccional, entorno, foco, leno, llamas, malla, mate, mix, modelo, pbr, piedra, polvo, pon, pr, recorte, ruidoV, terreno, triplanar, tubo, v3, vasija, type Ctx} from '../util';

type Datos = {poses: string[]; n: number; idx: number[]};
/** mano articulada: mezcla de poses y restos de barro */
export const mano = async (c: Ctx, izquierda = false) => {
	const [d, bin] = await Promise.all([
		fetch(c.url('modelos/mano.json')).then((r) => r.json() as Promise<Datos>),
		fetch(c.url('modelos/mano.bin')).then((r) => r.arrayBuffer()),
	]);
	const A = new Float32Array(bin);
	const n3 = d.n * 3;
	const g = new THREE.BufferGeometry();
	const base = A.slice(0, n3);
	g.setAttribute('position', new THREE.BufferAttribute(base.slice(), 3));
	g.setIndex(new THREE.BufferAttribute(new Uint32Array(d.idx), 1));
	g.computeVertexNormals();
	g.setAttribute('pb', new THREE.BufferAttribute(base, 3));
	g.setAttribute('nb', new THREE.BufferAttribute((g.attributes.normal.array as Float32Array).slice(), 3));
	const {fbm} = ruidoV(izquierda ? 8 : 5);
	const col = new Float32Array(n3);
	const nb = g.attributes.nb.array as Float32Array;
	const piel = new THREE.Color('#d9c3b4');
	const palma = new THREE.Color('#f7e2d2');
	const barro = new THREE.Color('#c9c4ae');
	const q = new THREE.Color();
	for (let i = 0; i < d.n; i++) {
		const x = base[i * 3];
		const y = base[i * 3 + 1];
		const z = base[i * 3 + 2];
		const f = fbm(x * 3, y * 3, z * 3, 4);
		q.copy(piel).lerp(palma, Math.max(0, nb[i * 3 + 2]) * 0.6 * (y > -0.2 ? 1 : 0));
		const dedo = pr(y, 0.5, 1.7, curvas.lin) * 0.62 + Math.max(0, nb[i * 3 + 2]) * 0.35 + (y > -0.35 ? 0.12 : 0);
		const b = pr(dedo + f * 1.3 + fbm(x * 11, y * 11, z * 11, 3) * 0.45, 0.42, 0.72, curvas.lin);
		q.lerp(barro, b * 0.85);
		q.multiplyScalar(1 + f * 0.25);
		q.toArray(col, i * 3);
	}
	g.setAttribute('color', new THREE.BufferAttribute(col, 3));
	const m = await triplanar(c, 'piel', {esc: 0.9, relieve: 0.03, rug: 0.62, vcol: true, pb: true, tinte: '#ffffff', env: 0.8});
	m.side = THREE.DoubleSide;
	const o = malla(g, m);
	o.frustumCulled = false;
	const G = new THREE.Group();
	G.add(o);
	if (izquierda) o.scale.x = -1;
	const P = g.attributes.position as THREE.BufferAttribute;
	/** mezcla [pose, peso] */
	const pose = (w: [string, number][]) => {
		const a = P.array as Float32Array;
		a.fill(0);
		for (const [k, p] of w) {
			const j = d.poses.indexOf(k) * n3;
			if (j < 0) throw new Error(k);
			if (p) for (let i = 0; i < n3; i++) a[i] += A[j + i] * p;
		}
		P.needsUpdate = true;
		g.computeVertexNormals();
	};
	return {g: G, pose};
};

/** orienta un grupo con ejes locales Y (dedos) y Z (palma) hacia direcciones del mundo */
const orienta = (g: THREE.Object3D, dedos: V3, palma: V3, giro = 0) => {
	const y = v3(...dedos).normalize();
	const z = v3(...palma);
	z.addScaledVector(y, -z.dot(y)).normalize();
	const x = y.clone().cross(z);
	g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
	if (giro) g.rotateY(giro);
};

const taller = async (c: Ctx, s: THREE.Scene) => {
	const [tabla, tierra, adobe] = await Promise.all([pbr(c, 'madera', {tinte: '#a08a78', nor: 1.2, env: 0.5}), mate(c, 'tierra', {tinte: '#cbbba8'}), mate(c, 'adobe', {tinte: '#b8a88c', nor: 1.2})]);
	const t = malla(bloque(6.4, 0.3, 4.6, 5, 0.006, 0.22, 18), tabla);
	t.position.y = -0.15;
	s.add(t);
	const su = malla(terreno(60, 50, 60, 50, () => 0, 0.12), tierra);
	su.position.y = -2.2;
	s.add(su);
	const mu = malla(new THREE.PlaneGeometry(50, 26), adobe);
	mu.position.set(0, 7, -14);
	s.add(mu);
	const mu2 = malla(new THREE.PlaneGeometry(50, 26), adobe);
	mu2.position.set(0, 7, 16);
	mu2.rotation.y = Math.PI;
	mu2.castShadow = false;
	s.add(mu2);
	return {tabla, tierra, adobe};
};
const CORTE_A = Math.round(2.7 * 30) / 30 - 0.5 / 30;

export const e5a = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'exterior');
	s.environmentIntensity = 0.42;
	await taller(c, s);
	const [der, izq, barro, seco] = await Promise.all([mano(c), mano(c, true), triplanar(c, 'humedo', {esc: 0.55, relieve: 0.05, rug: 0.48, env: 1.1}), triplanar(c, 'humedo', {esc: 0.5, relieve: 0.06, rug: 0.75, tinte: '#d8c8b8'})]);
	s.add(der.g, izq.g);
	const gB = new THREE.SphereGeometry(0.66, 96, 72);
	const bola = malla(gB, barro);
	s.add(bola);
	const P0 = (gB.attributes.position.array as Float32Array).slice();
	const {fbm} = ruidoV(21);
	const deform = (t: number) => {
		const p = gB.attributes.position;
		// de terrón irregular a esfera compacta
		const k = mix(0.42, 0.11, pr(t, 0, 5.6, curvas.sua));
		for (let i = 0; i < p.count; i++) {
			const x = P0[i * 3];
			const y = P0[i * 3 + 1];
			const z = P0[i * 3 + 2];
			const e = 1 + k * fbm(x * 1.7 + 3, y * 1.7 + t * 0.22, z * 1.7, 3) + k * 0.16 * fbm(x * 7, y * 7, z * 7, 2);
			p.setXYZ(i, x * e, y * e, z * e);
		}
		p.needsUpdate = true;
		gB.computeVertexNormals();
	};
	// barro reservado, cuenco y restos
	const r = rng(6);
	const ped = (x: number, z: number, e: number, sem: number) => {
		const q = malla(piedra(sem, 4, 0.42, 0.5), seco);
		q.scale.setScalar(e);
		q.position.set(x, e * 0.42, z);
		s.add(q);
	};
	ped(-2.1, -1.3, 0.8, 4);
	ped(-1.3, -1.75, 0.42, 5);
	const cu = await vasija(c, 'cajete', {ext: {tinte: '#c2b49a'}});
	cu.g.position.set(1.95, 0.0, -1.35);
	cu.g.scale.setScalar(1.45);
	s.add(cu.g);
	const agua = malla(new THREE.CircleGeometry(0.72, 48), new THREE.MeshStandardMaterial({color: '#3a2a1e', roughness: 0.06, metalness: 0.2}));
	agua.rotation.x = -Math.PI / 2;
	agua.position.set(1.95, 0.72, -1.35);
	s.add(agua);
	s.add(copias(piedra(9, 2, 0.4, 0.6), seco, Array.from({length: 60}, () => ({p: [(r() - 0.5) * 5, 0.02, (r() - 0.5) * 3.6] as V3, e: 0.012 + r() ** 3 * 0.07, r: [r() * 6, r() * 6, 0] as V3}))));
	// quien modela, siempre fuera de foco
	const tela = new THREE.MeshLambertMaterial({color: '#a5927e'});
	const brazo = await mate(c, 'piel', {tinte: '#d9c3b4'});
	const cuerpo = new THREE.Group();
	const tor = malla(new THREE.SphereGeometry(1, 48, 32), tela);
	tor.scale.set(1.9, 3.6, 1.0);
	tor.position.set(0, 1.9, 4.6);
	cuerpo.add(tor);
	for (const k of [-1, 1]) cuerpo.add(malla(tubo([v3(k * 0.98, 0.95, 2.6), v3(k * 1.35, 0.9, 3.5), v3(k * 1.75, 1.5, 4.1), v3(k * 1.7, 2.2, 4.3)], (q) => mix(0.36, 0.5, q), 40, 18), brazo), malla(tubo([v3(k * 1.4, 0.85, 3.45), v3(k * 1.75, 1.6, 4.0), v3(k * 1.75, 2.6, 4.4), v3(k * 1.3, 4.0, 4.7)], (q) => mix(0.6, 0.95, q), 30, 20), tela));
	s.add(cuerpo);
	const sol = pon(s, direccional('#ffdcae', 5.4, [-6.5, 7.5, -3.6], [0, 0.6, 0], 4.2));
	s.add(recorte('#ffe9d2', 1.0, [3, 5, 8]), recorte('#9fbbe0', 0.6, [7, 3, -3]));
	const pv = polvo(110, [7, 4, 6], [0, 1.6, -1], 8, 6, '#ffdcae', 0.35);
	s.add(pv.p);
	const C = v3(0, 0.98, 0);
	return {
		escena: s,
		camara: (t): Camara => {
			if (t < CORTE_A) {
				const k = (t + 0.4) / (CORTE_A + 0.4);
				return {p: [mix(1.0, 0.45, k), mix(2.9, 2.6, k), mix(4.6, 4.2, k)], m: [0, 0.86, 0.1], fov: 32, ap: 0.085, foco: 4.1};
			}
			const k = (t - CORTE_A) / (6 - CORTE_A);
			return {p: [mix(-2.7, -1.9, k), mix(2.3, 2.5, k), mix(-4.6, -5.4, k)], m: [0, 0.92, 0.25], fov: 36, ap: 0.1, foco: mix(5.0, 5.6, k)};
		},
		sol: {luz: sol, radio: 0.7},
		cielo: {arriba: '#b5c3d2', abajo: '#c79f76', int: 0.95, centro: [0, 0.8, 0], radio: 4.4, tam: 1024},
		grado: {exp: 1.02, vin: 0.58, bloom: 0.28, frio: 0.3, sat: 0.95},
		porCuadro: (t) => {
			deform(t);
			const a = 0.5 + 0.5 * Math.sin(t * 5.4);
			der.pose([['copa', 1 - 0.55 * a], ['copa2', 0.55 * a]]);
			izq.pose([['copa', 0.45 + 0.55 * a], ['copa2', 0.55 - 0.55 * a]]);
		},
		actualiza: (t) => {
			pv.u.t.value = t;
			cuerpo.visible = t > CORTE_A;
			const w = Math.sin(t * 5.4);
			const w2 = Math.cos(t * 5.4);
			C.set(0.03 * w2, 0.98 + 0.03 * Math.sin(t * 2.7), 0.02 * w);
			bola.position.copy(C);
			bola.rotation.set(-0.5 * w + t * 0.55, t * 0.35, 0.3 * w2);
			orienta(der.g, [-0.1, -0.12 + 0.1 * w, -1], [-1, 0.12, -0.12], 0.12 * w);
			der.g.position.set(C.x + 0.97, C.y - 0.06 + 0.03 * w, C.z + 0.86 - 0.19 * w);
			orienta(izq.g, [0.1, -0.12 - 0.1 * w, -1], [1, 0.12, -0.12], -0.12 * w);
			izq.g.position.set(C.x - 0.97, C.y - 0.06 - 0.03 * w, C.z + 0.86 + 0.19 * w);
		},
	};
};

export const e5b = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'exterior');
	s.environmentIntensity = 0.42;
	await taller(c, s);
	const [f, a, b, mF, mM] = await Promise.all([modelo(c, 'figurilla'), modelo(c, 'molde-a'), modelo(c, 'molde-b'), triplanar(c, 'humedo', {esc: 0.7, relieve: 0.035, rug: 0.6, tinte: '#ffeedd'}), triplanar(c, 'barro', {esc: 0.6, relieve: 0.05, rug: 0.9, tinte: '#cdbfae'})]);
	const fig = malla(Object.values(f)[0], mF);
	const A = malla(Object.values(a)[0], mM);
	const B = malla(Object.values(b)[0], mM);
	const G = new THREE.Group();
	G.add(fig, A, B);
	G.position.set(0, 0.06, 0);
	s.add(G);
	const sol = pon(s, direccional('#ffdcae', 5.6, [-6, 7.0, 4.6], [0, 1.1, 0], 4.2));
	s.add(recorte('#9fbbe0', 1.5, [6, 3, -5]));
	const pv = polvo(110, [7, 4, 6], [0, 1.6, 0], 8, 6, '#ffdcae', 0.35);
	s.add(pv.p);
	const T = cue('s5', 'abre');
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - 5.6) / 1.6;
			return {p: [mix(-1.0, 0.2, k), mix(2.2, 2.0, k), mix(8.6, 8.0, k)], m: [mix(0.0, 0.32, k), 1.12, 0], fov: 32, ap: 0.12, foco: 8.0};
		},
		sol: {luz: sol, radio: 0.7},
		cielo: {arriba: '#b5c3d2', abajo: '#c79f76', int: 0.9, centro: [0, 1, 0], radio: 4.4, tam: 1024},
		grado: {exp: 1.02, vin: 0.6, bloom: 0.28, frio: 0.3, sat: 0.95},
		actualiza: (t) => {
			pv.u.t.value = t;
			const k = pr(t, T, T + 0.95, curvas.io);
			// la valva delantera se abre como un libro y deja ver la huella
			const th = 2.45 * k;
			A.rotation.set(0, th, 0);
			A.position.set(1.02 - 1.02 * Math.cos(th) + 0.42 * k, 0, 1.02 * Math.sin(th) + 0.25 * k);
			B.position.set(-0.55 * k, 0, -0.85 * k);
			B.rotation.set(-0.04 * k, 0.32 * k, 0.02 * k);
			G.rotation.y = -0.1 + 0.12 * (t - 5.6);
		},
	};
};

/** superficie de rollos: el perfil final más un relieve de cordones que se alisa de abajo hacia arriba */
export const e5c = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'exterior');
	s.environmentIntensity = 0.42;
	await taller(c, s);
	const [barro, der] = await Promise.all([triplanar(c, 'humedo', {esc: 0.6, relieve: 0.05, rug: 0.5, env: 1.1}), mano(c)]);
	const ex = (perf as unknown as Record<string, {ext: [number, number][]}>).rollo.ext;
	const pf = {r: ex.map((q) => q[0]), z: ex.map((q) => q[1])};
	const zt = pf.z[pf.z.length - 1];
	const radioEn = (h: number) => {
		let i = 1;
		while (i < pf.z.length - 1 && pf.z[i] < h) i++;
		const k = (h - pf.z[i - 1]) / (pf.z[i] - pf.z[i - 1] || 1);
		return mix(pf.r[i - 1], pf.r[i], Math.min(1, Math.max(0, k)));
	};
	const VU = 11;
	const rc = zt / VU / 2;
	// hélice continua: el radio de la vasija a la altura del cordón
	const NL = 1500;
	const pts: THREE.Vector3[] = [];
	const {n3} = ruidoV(31);
	for (let i = 0; i <= 420; i++) {
		const u = (i / 420) * VU;
		const h = Math.max(rc, (u - 0.5) * 2 * rc + rc);
		const a = -u * 2 * Math.PI;
		const R = Math.max(radioEn(Math.max(0.12, h)) - rc * 0.8, 0.1) + n3(u * 3, 1, 1) * 0.012;
		pts.push(v3(Math.cos(a) * R, h + n3(u * 4, 5, 1) * 0.008, Math.sin(a) * R));
	}
	const gT = tubo(pts, (q) => rc * 1.16 * (1 + 0.09 * n3(q * 160, 2, 2)), NL, 14, false, 60);
	const cor = malla(gT, barro);
	cor.frustumCulled = false;
	s.add(cor);
	const fondo = malla(new THREE.CylinderGeometry(0.52, 0.52, 0.12, 64), barro);
	fondo.position.y = 0.06;
	s.add(fondo);
	// superficie alisada que cubre los cordones
	const NU = 128;
	const NV = 90;
	const lis = new THREE.PlaneGeometry(1, 1, NU, NV);
	const pl = lis.attributes.position;
	const liso = malla(lis, barro);
	liso.frustumCulled = false;
	liso.userData.proyecta = true;
	(liso.material as THREE.Material).side = THREE.DoubleSide;
	s.add(liso);
	const alisa = (H: number) => {
		for (let j = 0; j <= NV; j++)
			for (let i = 0; i <= NU; i++) {
				const h = (1 - j / NV) * Math.max(H, 0.02);
				const a = (i / NU) * 2 * Math.PI;
				const orilla = pr(h, H - 0.28, H, curvas.lin);
				const R = radioEn(Math.max(0.03, h)) + rc * 0.48 - rc * 0.95 * orilla ** 2 + n3(Math.cos(a) * 2.2, h * 2.5, Math.sin(a) * 2.2) * 0.022 + n3(Math.cos(a) * 6, h * 9, Math.sin(a) * 6) * 0.007;
				pl.setXYZ(j * (NU + 1) + i, Math.cos(a) * R, h, Math.sin(a) * R);
			}
		pl.needsUpdate = true;
		lis.computeVertexNormals();
	};
	// rollos en espera sobre la tabla
	for (const [x, z, a, l] of [[-2.0, 0.6, 0.35, 2.3], [-2.25, 0.1, 0.28, 2.0], [2.1, -1.2, -0.5, 2.2]]) {
		const q = malla(tubo([-0.5, -0.2, 0.15, 0.5].map((k) => v3(k * l, rc * 1.1, 0.06 * Math.sin(k * 7))), (k) => rc * 1.12 * Math.min(1, Math.sqrt(Math.max(0, 1 - (2 * k - 1) ** 20))) + 1e-3, 90, 14, false, 6), barro);
		q.position.set(x, 0, z);
		q.rotation.y = a;
		s.add(q);
	}
	s.add(der.g);
	const sol = pon(s, direccional('#ffdcae', 5.6, [-6.5, 6.5, 3.2], [0, 0.7, 0], 4.2));
	s.add(recorte('#9fbbe0', 1.4, [6, 3, -5]));
	const pv = polvo(110, [7, 4, 6], [0, 1.6, 0], 8, 6, '#ffdcae', 0.35);
	s.add(pv.p);
	const T0 = cue('s5', 'rollo0');
	const T1 = cue('s5', 'rollo1');
	const u = (t: number) => mix(0.24, 1, pr(t, T0, T1, curvas.lin));
	const giro = (t: number) => (t - T0) * 1.15;
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - T0) / 2.4;
			return {p: [mix(1.6, 0.9, k), mix(2.9, 2.35, k), mix(4.9, 5.3, k)], m: [0, mix(0.55, 0.78, k), 0], fov: 32, ap: 0.085, foco: 4.6};
		},
		sol: {luz: sol, radio: 0.7},
		cielo: {arriba: '#b5c3d2', abajo: '#c79f76', int: 0.95, centro: [0, 0.8, 0], radio: 4.4, tam: 1024},
		grado: {exp: 1.02, vin: 0.6, bloom: 0.28, frio: 0.3, sat: 0.95},
		porCuadro: (t) => {
			alisa(mix(0.0, zt * 0.62, pr(t, T0 + 0.35, T1 + 0.25, curvas.sua)));
			der.pose([['pinza', 1]]);
		},
		actualiza: (t) => {
			pv.u.t.value = t;
			const k = u(t);
			gT.setDrawRange(0, Math.floor(k * NL) * 14 * 6);
			// la vasija gira despacio sobre la tabla, movida a mano: no hay eje ni torno
			const g = giro(t);
			const i = Math.min(420, Math.floor(k * 420));
			const q = pts[i];
			const a = Math.atan2(q.z, q.x);
			// el extremo del rollo se mantiene a la derecha de la cámara
			const obj = 0.25 + 0.12 * Math.sin(t * 3);
			const rot = a - obj;
			cor.rotation.y = rot;
			liso.rotation.y = rot;
			void g;
			const R = Math.hypot(q.x, q.z);
			const p = v3(Math.cos(obj) * R, q.y + rc, Math.sin(obj) * R);
			orienta(der.g, [-0.62, -0.42, -0.62], [-0.45, -0.85, 0.1], 0);
			der.g.position.copy(p).add(v3(0.98, 0.98, 0.92));
		},
	};
};

export const e5d = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'fuego');
	s.environmentIntensity = 0.22;
	s.fog = new THREE.Fog('#0b0f17', 14, 46);
	const [tierra, corteza, o1, o2, o3, cj, cj2, pi] = await Promise.all([
		mate(c, 'tierra', {tinte: '#a2968a', nor: 1.1}),
		mate(c, 'madera', {tinte: '#8b7666', nor: 1.6}),
		vasija(c, 'olla', {ext: {tinte: '#b8a890'}}),
		vasija(c, 'olla', {ext: {tinte: '#a89880'}}),
		vasija(c, 'cajete', {ext: {tinte: '#b8a890'}}),
		vasija(c, 'cajete', {ext: {tinte: '#a89880'}}),
		vasija(c, 'cajete', {ext: {tinte: '#b0a48c'}}),
		pbr(c, 'adobe', {tinte: '#6d6a66', env: 0.4}),
	]);
	const {fbm} = ruidoV(4);
	s.add(malla(terreno(70, 60, 150, 130, (x, z) => fbm(x * 0.25, 0, z * 0.25) * 0.4 + fbm(x * 1.6, 1, z * 1.6) * 0.05 + Math.max(0, -z - 14) * 0.18 * (1 + fbm(x * 0.1, 3, 1)), 0.16), tierra));
	const pone = (g: THREE.Object3D, p: V3, e: number, r: V3) => {
		g.position.set(...p);
		g.scale.setScalar(e);
		g.rotation.set(...r);
		s.add(g);
	};
	pone(o1.g, [-1.15, 0.55, 0.1], 1.15, [0.05, 0.4, 0.22]);
	pone(o2.g, [1.2, 0.5, -0.35], 1.25, [0.1, 2, -0.2]);
	pone(cj2.g, [-0.55, 2.2, 0.0], 1.35, [Math.PI + 0.12, 1, 0.1]);
	pone(o3.g, [0.15, 0.4, 0.95], 1.15, [-0.12, 0.2, 0.16]);
	pone(cj.g, [0.95, 2.35, -0.3], 1.3, [Math.PI - 0.15, 1, -0.12]);
	const r = rng(8);
	for (let i = 0; i < 22; i++) {
		const a = (i / 22) * 6.283 + r() * 0.2;
		const d = 2.5 + r() * 0.7;
		const h = 0.5 + r() * 1.3;
		s.add(malla(leno([Math.cos(a) * d, 0.12 + r() * 0.2, Math.sin(a) * d], [Math.cos(a + 0.5) * 0.65, h, Math.sin(a + 0.5) * 0.65], 0.09 + r() * 0.08, 100 + i), corteza));
	}
	const brasa = new THREE.MeshStandardMaterial({color: '#2a1610', emissive: '#ff5a14', emissiveIntensity: 2.4, emissiveMap: corteza.map, roughness: 1});
	s.add(copias(piedra(8, 2, 0.35, 0.6), brasa, Array.from({length: 170}, () => {
		const a = r() * 6.283;
		const d = Math.sqrt(r()) * 2.1;
		return {p: [Math.cos(a) * d, 0.1 + r() * 0.3 * (1 - d / 2.4), Math.sin(a) * d] as V3, e: 0.07 + r() * 0.14, r: [r() * 6, r() * 6, 0] as V3};
	})));
	s.add(copias(piedra(3, 3, 0.25, 0.4), pi, Array.from({length: 11}, (_, i) => {
		const a = (i / 11) * 6.283 + 0.2;
		return {p: [Math.cos(a) * 3.5, 0.18, Math.sin(a) * 3.3] as V3, e: 0.36 + r() * 0.18, r: [r(), r() * 6, r()] as V3};
	})));
	const f1 = llamas(60, {centro: [0, 0.15, 0], radio: 2.0, alto: 4.6, tam: 2.6, vel: 0.95, sem: 5, op: 0.8});
	const f2 = llamas(36, {centro: [0, 0.2, 1.1], radio: 1.3, alto: 2.2, tam: 1.5, vel: 1.3, sem: 9, op: 0.75});
	const hu = llamas(18, {centro: [0, 4.2, -0.6], radio: 1.0, alto: 9, tam: 3.0, vel: 0.15, sem: 2, humo: true, color: '#6d5648', op: 0.35});
	s.add(hu.x, f1.x, f2.x);
	const ch = polvo(150, [5, 9, 5], [0, 4.5, 0], 7, 12, '#ff9a40', 1.6);
	s.add(ch.p);
	const luz = new THREE.PointLight('#ff9a52', 90, 0, 2);
	luz.position.set(0, 1.2, 3.0);
	const luz2 = new THREE.PointLight('#ff7a30', 60, 0, 2);
	luz2.position.set(0, 2.4, 0);
	s.add(luz, luz2);
	const sol = pon(s, direccional('#7f9cc8', 1.3, [-9, 9, -7], [0, 1, 0], 6));
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - 9) / 2;
			return {p: [mix(-1.8, 0.2, k), mix(1.9, 2.5, k), mix(12.6, 13.4, k)], m: [0, 1.95, 0], fov: 36, ap: 0.16, foco: 12};
		},
		sol: {luz: sol, radio: 0.8},
		cielo: {arriba: '#3a4a66', abajo: '#4a3426', int: 0.6, centro: [0, 1, 0], radio: 6},
		grado: {exp: 1.1, vin: 0.6, bloom: 0.6, umbral: 1.0, frio: 0.4, sat: 0.92},
		actualiza: (t) => {
			for (const x of [f1, f2, hu]) x.u.t.value = t;
			ch.p.position.y = ((t * 1.4) % 3) - 1;
			ch.u.t.value = t * 3;
			luz.intensity = 26 + 5 * Math.sin(t * 13) + 3.5 * Math.sin(t * 21.7 + 1) + 2 * Math.sin(t * 34);
			luz2.intensity = 24 + 5 * Math.sin(t * 15 + 2) + 3 * Math.sin(t * 27);
		},
	};
};
void foco;
